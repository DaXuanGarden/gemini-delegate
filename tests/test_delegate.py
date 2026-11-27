import json
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import delegate
import mcp_server


class DelegateTests(unittest.TestCase):
    def setUp(self):
        self.job = json.loads((ROOT / "examples/quickstart.json").read_text())
        self.job["workspace"] = str(ROOT / "examples")

    def candidate(self, text):
        return {
            "status": "completed",
            "model": "fake-for-test",
            "steps": [{"type": "model_output", "content": [{"type": "text", "text": text}]}],
        }

    @patch.object(delegate, "call_api")
    def test_accepted_answer_is_unchanged_and_no_extra_request(self, api):
        text = "由 10 人增至 25 人，绝对增量是 15 人。"
        api.return_value = self.candidate(text)
        response = delegate.execute({**self.job, "transport": "api"}, "run")
        self.assertEqual(response["checks"], {"status": "pass", "missing_text": []})
        self.assertEqual(response["answer"], text)
        self.assertEqual(api.call_count, 1)

    @patch.object(delegate, "call_api")
    def test_missing_anchor_is_reported_without_another_request(self, api):
        text = "由 10 人增至 25 人。"
        api.return_value = self.candidate(text)
        response = delegate.execute({**self.job, "transport": "api"}, "run")
        self.assertEqual(response["checks"], {"status": "review", "missing_text": ["15"]})
        self.assertEqual(response["answer"], text)
        self.assertEqual(api.call_count, 1)

    def test_preview_does_not_require_credentials_or_contact_api(self):
        with patch.dict(os.environ, {"GEMINI_API_KEY": ""}), patch.object(delegate, "call_api") as api:
            response = delegate.execute({**self.job, "transport": "api"}, "dry-run")
        api.assert_not_called()
        self.assertEqual(response["status"], "dry_run")
        self.assertEqual(response["url"], delegate.API_URL)
        self.assertFalse(response["store"])

    def test_prompt_requests_a_reader_ready_answer(self):
        body, _, _ = delegate.prepare({**self.job, "transport": "api"})
        instruction = body["system_instruction"]
        self.assertIn("reader-ready answer in the user's language", instruction)
        self.assertIn("Put the requested deliverable first", instruction)
        self.assertIn("Claim only actions actually completed", instruction)

    @patch.object(delegate.url_request, "build_opener")
    def test_direct_call_uses_fixed_url_header_and_stateless_body(self, build_opener):
        response = Mock()
        response.read.return_value = json.dumps(self.candidate("A")).encode()
        build_opener.return_value.open.return_value.__enter__.return_value = response
        with patch.dict(os.environ, {"GEMINI_API_KEY": "local-test-placeholder"}):
            result = delegate.call_api({"model": "gemini-flash-lite-latest", "store": False, "input": []})
        request = build_opener.return_value.open.call_args.args[0]
        self.assertEqual(request.full_url, delegate.API_URL)
        self.assertEqual(request.get_method(), "POST")
        self.assertEqual(request.get_header("X-goog-api-key"), "local-test-placeholder")
        self.assertFalse(json.loads(request.data)["store"])
        self.assertFalse(json.loads(request.data)["stream"])
        self.assertEqual(result["status"], "completed")
        self.assertIsNone(delegate.RefuseRedirect().redirect_request(None, None, 302, "", {}, "https://example.org"))

    @patch.object(delegate, "call_cli")
    def test_cli_transport_keeps_existing_response(self, cli):
        cli.return_value = self.candidate("10 人、25 人和 15 人。")
        response = delegate.execute({**self.job, "transport": "cli"}, "run")
        self.assertEqual(response["transport"], "cli")
        self.assertEqual(cli.call_args.args[1], "generate")

    @patch.object(delegate, "call_api")
    def test_mcp_refuses_an_attachment_outside_bound_workspace(self, api):
        root = ROOT / "examples"
        response = mcp_server.invoke({"arguments": {
            "task": "scope check", "skills": ["demo-explainer"], "attachments": ["~/outside-workspace.md"],
            "transport": "api"
        }}, root)
        self.assertTrue(response["isError"])
        api.assert_not_called()

    @patch.object(delegate, "call_api")
    def test_mcp_accepts_a_direct_task_without_a_skill(self, api):
        api.return_value = self.candidate("Result")
        root = ROOT / "examples"
        response = mcp_server.invoke({"arguments": {
            "task": "Review the layout.", "attachments": ["figure.png"], "transport": "api"
        }}, root)
        result = response["structuredContent"]
        self.assertEqual(result["answer"], "Result")
        self.assertEqual(result["skills"], [])
        self.assertEqual(result["attachments"], [{"name": "figure.png", "type": "image"}])


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""Expose the same Gemini delegation command as one workspace-scoped MCP tool."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
from zipfile import BadZipFile
from xml.etree import ElementTree

from delegate import execute, UserError

VERSIONS = ("2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05")
TOOL = {
    "name": "run_skill",
    "description": "Send a task to Gemini with optional Codex Skills and explicitly selected workspace files.",
    "inputSchema": {
        "type": "object",
        "properties": {
            "task": {"type": "string"},
            "skills": {"type": "array", "items": {"type": "string"}},
            "refs": {"type": "array", "items": {"type": "string"}},
            "attachments": {"type": "array", "items": {"type": "string"}},
            "operation": {"type": "string", "enum": ["answer", "image_edit"]},
            "output": {"type": "string"},
            "model": {"type": "string"},
            "transport": {"type": "string", "enum": ["auto", "api", "cli"]},
            "required_text": {"type": "array", "items": {"type": "string"}},
        },
        "required": ["task"],
        "additionalProperties": False,
    },
    "annotations": {"openWorldHint": True, "idempotentHint": False},
}


def invoke(params, root):
    try:
        arguments = params.get("arguments", {})
        if not isinstance(arguments, dict) or "workspace" in arguments:
            raise UserError("The MCP server determines the approved workspace.")
        result = execute({**arguments, "workspace": str(root)}, "run", attachment_root=root)
    except UserError as error:
        result = {"status": "error", "message": str(error)}
    except (BadZipFile, ElementTree.ParseError, OSError, subprocess.TimeoutExpired, ValueError, TypeError, KeyError) as error:
        result = {"status": "error", "message": f"Cannot finish the selected task ({type(error).__name__})."}
    reply = {"content": [{"type": "text", "text": json.dumps(result, ensure_ascii=False)}],
             "structuredContent": result}
    if result["status"] == "error":
        reply["isError"] = True
    return reply


def dispatch(request, root):
    envelope = {"jsonrpc": "2.0", "id": request.get("id") if isinstance(request, dict) else None}
    if not isinstance(request, dict) or request.get("jsonrpc") != "2.0" or not isinstance(request.get("method"), str):
        return {**envelope, "error": {"code": -32600, "message": "Invalid request"}}
    if "id" not in request:
        return None
    params = request.get("params", {})
    method = request["method"]
    if not isinstance(params, dict):
        return {**envelope, "error": {"code": -32602, "message": "Invalid params"}}
    if method == "initialize":
        version = params.get("protocolVersion")
        result = {"protocolVersion": version if version in VERSIONS else VERSIONS[0],
                  "capabilities": {"tools": {}}, "serverInfo": {"name": "gemini-delegate", "version": "0.1.0"}}
    elif method == "ping":
        result = {}
    elif method == "tools/list":
        result = {"tools": [TOOL]}
    elif method == "tools/call" and params.get("name") == TOOL["name"]:
        result = invoke(params, root)
    else:
        return {**envelope, "error": {"code": -32601, "message": "Method or tool not found"}}
    return {**envelope, "result": result}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, required=True)
    root = parser.parse_args().workspace.resolve(strict=True)
    if not root.is_dir():
        parser.error("workspace must be a directory")
    sys.stdout.reconfigure(encoding="utf-8")
    for line in sys.stdin.buffer:
        try:
            response = dispatch(json.loads(line), root)
        except (json.JSONDecodeError, UnicodeError):
            response = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}}
        if response is not None:
            print(json.dumps(response, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()

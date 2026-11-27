---
name: gemini-delegate
description: Delegate a task to Gemini with any selected Codex Skills, prose, documents, or images. Use when the user explicitly asks Gemini to do the work.
---

# Delegate to Gemini

Interpret each named `$skill` as a Skill for Gemini to follow. Include its applicable references in `refs` as `skill-name:references/topic.md`. For a direct task without a selected Skill, omit `skills`.

Send the task and selected materials to `gemini-delegate.run_skill` when that MCP server is bound to the current project. Otherwise call `python3 -B <this-skill-directory>/scripts/delegate.py run` with the same JSON fields on stdin and add `workspace` with the absolute project path. Resolve the script relative to this `SKILL.md`.

## Codex supervision

- **Dispatch.** Give Gemini the goal, selected Skills and materials, and any explicit acceptance criteria. Use `required_text` for exact literals that must appear in the final answer, such as citation keys or figures with their units.
- **Check by default.** Read the deliverable once against the supplied sources and the user's explicit requirements. Present a passing answer verbatim with any checks or advice outside it. For a material defect, identify the issue and its evidence. For a source fact you cannot verify, show what the author needs to confirm.
- **One revision when requested.** A verified factual error or unmet requirement can trigger one additional Gemini call. Send the original task, the passage to revise, the evidence, and the smallest requested fix. Reuse the original Skills, materials, and model. Ask for replacement text limited to the affected passage. Splice the replacement into the draft and check the full result once. Keep the best defensible draft and disclose unresolved issues. The limit is two Gemini calls for the task.
- **Off when requested.** Deliver Gemini's answer as received.

## Return a readable result

Ask Gemini to put the requested deliverable first, use the user's language, and separate the deliverable from explanations. Follow the selected Skill's output contract and the user's requested format. Avoid process narration and repeated task summaries.

When returning the result to the user, keep the deliverable complete and preserve its wording after it passes review. Add only helpful Markdown structure, such as a short heading or paragraph breaks, without rewriting or omitting content. Do not carry over an unrelated model preamble or tool log. For a short answer or polished paragraph, return it directly. For a long analysis, lead with a concise conclusion, then organize findings under task-specific headings and keep evidence beside each finding. The conclusion supplements the full deliverable and does not replace it. Put editing rationale outside the revised text. Link to a verified file artifact instead of pasting its contents. Keep the Codex check to one short note when it helps the user understand what was verified or remains uncertain.

Do not expose the MCP envelope, raw JSON, Skill hashes, shell commands, or internal dispatch notes. Mention the actual model only when the user asks or when it helps explain a failure. If Gemini or an attachment operation fails, state what did not complete and the actionable error. Never present a Codex fallback as Gemini's output. For a long or structured result, read `references/response-contract.md` before returning the final answer.

The CLI can use Gemini's REST API with `GEMINI_API_KEY`, or Google's `gemini-api` CLI with its configured credentials. Set `transport` to `api` or `cli` when the user names a specific route.

Use `operation: "image_edit"` with a new workspace `output` path when the user asks for a changed image. Text work, document work, and image critique use `answer`. Report the actual model and return the answer or image path. Preserve the selected model when the provider reports an error. `plan` lists which inputs will be used without making a network call.

If the task requires a Skill's local script, an app, an MCP connector, or workspace changes, use a Gemini agent runtime with those capabilities, or apply the user's Codex-side execution workflow if authorized. A text answer alone cannot demonstrate that a required tool ran. For academic edits, preserve the selected Skill's output and review requirements.

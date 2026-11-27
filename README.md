# Gemini Delegate

> Use the skills you already trust. Let Gemini do the task. Get a clear, checked handoff in Codex.

[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-Codex-276EF1)](https://agentskills.io/)
[![skills.sh](https://skills.sh/b/DaXuanGarden/gemini-delegate)](https://skills.sh/DaXuanGarden/gemini-delegate)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-3776AB)](https://www.python.org/)
[![MIT License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**One Codex entry point for delegating work to Gemini with any selected local Skill, text, and explicitly chosen files.** Codex frames the task, checks the result, and returns it in a readable form.

English is the primary README. [简体中文](README.zh-CN.md)

## How It Works

```mermaid
flowchart LR
    U([You]) --> C[Codex and Gemini Delegate]
    C -->|Selected Skill and files| R[Shared Python runner]
    R -->|REST API or official CLI| G[Gemini Interactions API]
    G --> D[Draft, analysis, or image]
    D --> C
    C -->|Readable result and evidence check| U

    classDef human fill:#f1f5f9,stroke:#475569,color:#0f172a
    classDef host fill:#dbeafe,stroke:#2563eb,color:#172554
    classDef runner fill:#dcfce7,stroke:#16a34a,color:#052e16
    classDef model fill:#fef3c7,stroke:#d97706,color:#451a03
    class U human
    class C host
    class R runner
    class G,D model
```

The Python runner and optional stdio MCP use the same implementation. API requests set `store: false`. The direct REST route uses `GEMINI_API_KEY`; the official [`gemini-api` CLI](https://github.com/google-gemini/gemini-api-cli) can use its configured credentials.

## Quick Start

Install the Skill from your project directory.

```bash
npx skills add DaXuanGarden/gemini-delegate --skill gemini-delegate -a codex
```

To install it for all Codex projects, add `-g`.

Configure either direct API access or the official CLI. For direct access, set `GEMINI_API_KEY` in the environment inherited by Codex. For the CLI route, run `gemini-api auth login` and choose `transport: "cli"` or leave transport on `auto` with no API key in the environment.

Then give Codex a task.

> Use `$gemini-delegate`. Ask Gemini to follow `$nan-paper-polish` on the attached Discussion. Preserve the study design, sample size, units, and citations. Return clean LaTeX and brief revision notes.

The named Skill must already be installed and available in the project or Codex skill directory. Without a selected Skill, Gemini can still handle a direct task.

## Readable Handoff

Gemini writes the requested deliverable in the user's language and puts it first. Codex checks facts and explicit requirements against the supplied material. A passing deliverable keeps Gemini's wording. Codex may add useful headings or paragraph breaks, then places a brief check outside the deliverable.

For long analyses, Codex leads with a concise conclusion and keeps the full requested report below it. For edits, the clean text and editing rationale stay separate. For generated files, Codex verifies the artifact before linking it. Raw MCP JSON, Skill hashes, and tool logs stay out of the user-facing answer.

| Mode | Codex behavior | Gemini calls |
|---|---|---:|
| Default check | Verify once, then return a passing draft as written | 1 |
| Revise once | When requested, send a material issue and its evidence back for one targeted revision | 1 or 2 |
| Off | Return Gemini's answer without a Codex review | 1 |

The exact-string `required_text` option checks literal anchors such as a sample size or citation key. It does not check scientific meaning. Codex reviews the evidence and reports facts it cannot verify. See [supervision details](references/supervision.md) and the [user-facing response contract](references/response-contract.md).

## Inputs and Limits

| Input | Handling |
|---|---|
| Text, Markdown, LaTeX, CSV, TSV, JSON, BibTeX | Sent as text |
| DOCX | Paragraph and table text is extracted locally |
| PDF, PNG, JPEG, WebP | Sent as supported Gemini document or image input |
| Image-edit request | Saves a new JPEG in the selected workspace. PNG conversion currently uses macOS `sips` |
| Skill instructions | Reads selected `SKILL.md` files and only the references named for the task |

Choose up to four Skills. Selected Skill documentation is limited to 250 KB, and explicitly selected attachments to 8 MB combined. The DOCX path extracts text and does not preserve Word layout. Image editing depends on the selected model and Google project quota.

The API route follows instructions and content sent in the request. It cannot run a Skill's local scripts, access other MCP servers, or make workspace edits. For tasks that require those tools, use a Gemini agent runtime with the required capabilities or let Codex execute its own authorized tools.

## Credentials and Data

Gemini API usage and model availability depend on the Google project. A key in `GEMINI_API_KEY` selects direct REST in `auto` mode. Without it, `auto` uses the installed official CLI and its credentials. Set `transport` to `api` or `cli` to choose explicitly.

The request sends the task, selected Skill instructions, and explicitly selected attachments to Google's Gemini API. Do not include files you are not permitted to share. `store: false` disables Interactions API conversation storage for these requests. Review Google's applicable API data terms for retention beyond that setting.

## Optional MCP

The stdio server exposes `run_skill` and is useful when multiple Codex projects or clients should call the same runner. Run the command from the project root so attachments remain scoped to that workspace.

```bash
codex mcp add gemini-delegate -- python3 -B "$HOME/.agents/skills/gemini-delegate/scripts/mcp_server.py" --workspace "$PWD"
```

If you use a custom `CODEX_HOME` or install path, point the command at that installation. When the MCP server is not configured, the Skill calls the Python runner directly.

## Verified Examples

The repository includes synthetic text, manuscript, PDF, and figure fixtures. The [results log](examples/RESULTS.md) records model names and observed outputs.

`quickstart.json` and `document-and-figure.json` use the bundled `demo-explainer` Skill. `paper-text.json` is an additional replay that requires a separate local installation of `nan-paper-polish` and its listed references.

Highlights include:

- REST and official CLI text calls returned the requested change from 10 to 25 and its absolute increase of 15.
- A mixed DOCX, PDF, and image request recovered `137`, `19`, `Q72M`, and `ZEBRA-64` from the synthetic files.
- A Codex MCP smoke test returned a passing first draft unchanged.
- The image-edit request was validated offline. A live request returned HTTP 429, so no edited image is claimed.

## Verify Locally

Python 3.9 or later is required. Run from the repository root.

```bash
python3 -B scripts/delegate.py plan < examples/quickstart.json
python3 -B scripts/delegate.py run < examples/quickstart.json
python3 -B scripts/delegate.py plan < examples/document-and-figure.json
python3 -B scripts/delegate.py dry-run < examples/image-edit.json
python3 -B -m unittest discover -s tests
```

`plan` checks the task and selected inputs without contacting Gemini. `dry-run` previews request routing. `run` makes a real model request.

## Project Files

| Path | Purpose |
|---|---|
| `SKILL.md` | Codex dispatch, review, and response-format instructions |
| `scripts/delegate.py` | Shared direct REST and official CLI runner |
| `scripts/mcp_server.py` | Optional workspace-scoped stdio MCP server |
| `references/` | Supervision and user-facing response contracts |
| `examples/` | Synthetic tasks and input fixtures |
| `tests/` | Offline regression tests |

## References

- [Gemini Interactions API](https://ai.google.dev/gemini-api/docs/interactions)
- [Google Gemini API CLI](https://github.com/google-gemini/gemini-api-cli)
- [Agent Skills specification](https://agentskills.io/specification)
- [MIT License](LICENSE)

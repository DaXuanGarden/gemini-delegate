# Gemini Delegate

> 用你熟悉的 Skill 派活给 Gemini，再由 Codex 清楚地核对和交付。

[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-Codex-276EF1)](https://agentskills.io/)
[![skills.sh](https://skills.sh/b/DaXuanGarden/gemini-delegate)](https://skills.sh/DaXuanGarden/gemini-delegate)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-3776AB)](https://www.python.org/)
[![MIT License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**在 Codex 里用一个入口，把任意已安装的 Skill、任务文本和明确选择的文件交给 Gemini。** Codex 负责整理任务、核对结果，并把交付清楚地呈现给你。

English is the primary README. [Read in English](README.md)

## 工作流程

```mermaid
flowchart LR
    U([你]) --> C[Codex 与 Gemini Delegate]
    C -->|所选 Skill 与文件| R[共享 Python 执行器]
    R -->|REST API 或官方 CLI| G[Gemini Interactions API]
    G --> D[草稿、分析或图片]
    D --> C
    C -->|易读结果与依据核对| U

    classDef human fill:#f1f5f9,stroke:#475569,color:#0f172a
    classDef host fill:#dbeafe,stroke:#2563eb,color:#172554
    classDef runner fill:#dcfce7,stroke:#16a34a,color:#052e16
    classDef model fill:#fef3c7,stroke:#d97706,color:#451a03
    class U human
    class C host
    class R runner
    class G,D model
```

Python 执行器和可选的 stdio MCP 共用一套实现。API 请求设置 `store: false`。直连 REST 使用 `GEMINI_API_KEY`，官方 [`gemini-api` CLI](https://github.com/google-gemini/gemini-api-cli) 可使用它配置好的凭据。

## 快速开始

在项目目录中安装 Skill。

```bash
npx skills add DaXuanGarden/gemini-delegate --skill gemini-delegate -a codex
```

加 `-g` 可安装到用户级目录，供所有 Codex 项目使用。

配置 Gemini API Key 或官方 CLI。在 Codex 能继承到的环境中设置 `GEMINI_API_KEY` 可直连 API。使用 CLI 时运行 `gemini-api auth login`，然后显式选择 `transport: "cli"`，或者在环境里没有 API Key 时使用 `auto`。

然后用一句话派活。

> 用 `$gemini-delegate`，让 Gemini 按 `$nan-paper-polish` 润色附件里的 Discussion。保留研究设计、样本量、单位和引用，返回 LaTeX 净稿与简短修改说明。

点名的 Skill 必须已安装，并能从当前项目或 Codex Skill 目录找到。不点名 Skill 时，Gemini 仍可直接完成普通任务。

## 易读的结果回传

Gemini 按用户使用的语言，把主要交付放在前面。Codex 对照用户明确提出的要求和所给材料核对事实。通过验收的交付保留 Gemini 的原文，Codex 只添加有用标题或段落分隔，再把简短核验放在正文之外。

长篇分析先给简明结论，后面保留完整报告。润色正文和修改理由分开。生成文件后由 Codex 确认文件存在，再提供链接。原始 MCP JSON、Skill 哈希和工具日志不会混进用户看到的答复。

| 模式 | Codex 的处理方式 | Gemini 调用 |
|---|---|---:|
| 默认核对 | 核查一次，通过后按原文交付 | 1 次 |
| 返工一次 | 用户提出后，把有证据的实质问题交回 Gemini 修改一次 | 1 至 2 次 |
| 关闭监督 | 不做 Codex 审核，直接返回 Gemini 答案 | 1 次 |

`required_text` 可检查样本数、引用键等精确字符串，但无法判断科学含义。科学事实由 Codex 对照原材料检查，无法验证的内容会单独说明。详见[监督方式](references/supervision.md)和[用户交付格式](references/response-contract.md)。

## 输入与限制

| 输入 | 处理方式 |
|---|---|
| 文本、Markdown、LaTeX、CSV、TSV、JSON、BibTeX | 作为文本发送 |
| DOCX | 在本机提取正文和表格文本 |
| PDF、PNG、JPEG、WebP | 作为 Gemini 支持的文档或图片输入发送 |
| 图片编辑任务 | 在指定工作区保存新的 JPEG。PNG 转换目前使用 macOS `sips` |
| Skill 指令 | 读取所选 `SKILL.md` 及本次任务明确列出的参考文件 |

一次最多选择四个 Skill。所选 Skill 文档总量上限为 250 KB，明确选择的附件合计上限为 8 MB。DOCX 路径只提取文字，不保留 Word 排版。图片编辑受模型及 Google 项目配额影响。

REST API 会按请求里的指令和内容生成回答，但不能运行 Skill 的本地脚本、调用其他 MCP 或直接修改工作区。需要这些能力时，请使用具有相应工具的 Gemini Agent 运行环境，或让 Codex 执行它获准使用的工具。

## 凭据与数据

Gemini API 用量和模型可用性取决于 Google 项目。`GEMINI_API_KEY` 存在时，`auto` 使用直连 REST。没有环境变量时，`auto` 使用已安装的官方 CLI 及其凭据。可将 `transport` 设为 `api` 或 `cli` 来明确指定方式。

任务、所选 Skill 指令和明确选择的附件会发送到 Google Gemini API。请勿提交无权分享的文件。`store: false` 会关闭这些请求的 Interactions API 对话存储。该设置之外的数据保留方式请查看 Google 适用的 API 数据条款。

## 可选 MCP

stdio 服务提供 `run_skill`，适合多个 Codex 项目或客户端共用执行器。从项目根目录运行下面的命令，MCP 附件范围会绑定到该项目。

```bash
codex mcp add gemini-delegate -- python3 -B "$HOME/.agents/skills/gemini-delegate/scripts/mcp_server.py" --workspace "$PWD"
```

如果你使用自定义的 `CODEX_HOME` 或安装位置，请将命令里的路径改为对应位置。未配置 MCP 时，Skill 会直接调用 Python 执行器。

## 已验证示例

仓库附带合成文本、手稿、PDF 和图片。模型名称及实测输出见[结果记录](examples/RESULTS.md)。

`quickstart.json` 和 `document-and-figure.json` 使用仓库内置的 `demo-explainer` Skill。`paper-text.json` 是额外的本机回放示例，需要单独安装 `nan-paper-polish` 及其引用的参考文件。

部分结果如下。

- REST 和官方 CLI 文本调用都按要求计算了从 10 增至 25，绝对增加 15。
- DOCX、PDF 和图片混合输入分别读出合成材料中的 `137`、`19`、`Q72M` 和 `ZEBRA-64`。
- Codex 经 MCP 的冒烟测试通过后原样交付首稿。
- 图片编辑请求通过离线参数检查。真实调用返回 HTTP 429，因此没有声称图片已经生成。

## 本地验证

需要 Python 3.9 或更高版本。在仓库根目录运行。

```bash
python3 -B scripts/delegate.py plan < examples/quickstart.json
python3 -B scripts/delegate.py run < examples/quickstart.json
python3 -B scripts/delegate.py plan < examples/document-and-figure.json
python3 -B scripts/delegate.py dry-run < examples/image-edit.json
python3 -B -m unittest discover -s tests
```

`plan` 会检查任务和所选输入，不访问 Gemini。`dry-run` 预览请求方式。`run` 会发起真实模型请求。

## 仓库结构

| 路径 | 用途 |
|---|---|
| `SKILL.md` | Codex 的任务派发、审核和结果回传规则 |
| `scripts/delegate.py` | 共用的 REST API 和官方 CLI 执行器 |
| `scripts/mcp_server.py` | 可选的工作区范围 stdio MCP 服务 |
| `references/` | 监督和用户交付格式说明 |
| `examples/` | 合成任务与附件样例 |
| `tests/` | 离线回归测试 |

## 参考

- [Gemini Interactions API](https://ai.google.dev/gemini-api/docs/interactions)
- [Google Gemini API CLI](https://github.com/google-gemini/gemini-api-cli)
- [Agent Skills 规范](https://agentskills.io/specification)
- [MIT 许可](LICENSE)

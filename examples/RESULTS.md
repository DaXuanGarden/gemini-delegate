# 实测结果

合成样例的段落、手稿、PDF 和图可以从仓库重跑。以下为实测摘录，模型名称取自响应。

| 验证 | 实际模型 | 实际结果 |
|---|---|---|
| 直接 REST 文本 | `gemini-3.5-flash-lite` | 返回「从 10 增至 25，绝对增量是 15 人。」三个数字通过精确文本检查 |
| 官方 CLI 文本 | `gemini-3.5-flash-lite` | 返回「数据从 10 增至 25，绝对增量是 15 人。」三个数字通过精确文本检查 |
| 直接 REST 混合附件 | `gemini-3.5-flash-lite` | 读出 Word 里的 137 人和 19 天、PDF 上的 `Q72M`、图片里的 `ZEBRA-64`。建议补坐标轴与条形标签 |
| Codex 经 MCP 派活 | `gemini-3.5-flash-lite` | `run_skill` 调用一次，返回 `checks.status = pass`。Codex 逐字保留首稿，在稿件外回报验收 |
| 返工步骤回放 | `gemini-3.5-flash-lite` | 从给定首稿中取出有误句，用 CLI 请求一次。Gemini 将 `90 天` 改为 `19 天`。套回原稿后，第一段与首稿逐字一致 |
| 润色段落并保留引用 | `gemini-3.6-flash` | 加载写作 Skill 的入口和 10 份参考文件，保留样本 `116`、引用键 `synth116` 和 `was associated with` |
| 改图 | `gemini-nano-banana-2.1`（请求值） | 离线预览成功。真实 CLI 请求返回 HTTP 429，本次未生成图像 |

## Codex 的用户交付样式

成功时先呈现正文，再用一句话说明核验结果。下面是格式示例，底层模型信息和 MCP 返回结构不展示给用户。

```markdown
### 润色稿

In a cohort of 116 adults, walking was associated with sleep duration \cite{synth116}.

### Codex 核对

样本数、引用键和观察性关联措辞均与原文一致。
```

## 重跑

从仓库根目录执行。文本样例自带 `demo-explainer` Skill。如果设有 `GEMINI_API_KEY`，默认走 REST。也可以使用官方 CLI 的本机凭据。

```bash
python3 -B scripts/delegate.py run < examples/quickstart.json
python3 -B scripts/delegate.py run < examples/document-and-figure.json
python3 -B scripts/delegate.py dry-run < examples/image-edit.json
```

`paper-text.json` 使用本机已有的 `nan-paper-polish` 及其列出的参考文件。该次润色清稿如下。

```latex
In a cohort of 116 adults, walking was associated with sleep duration \cite{synth116}.
```

复跑 Codex 的原样交付场景时，将 [MCP](../README.md#mcp) 的 `--workspace` 绑定到仓库的 `examples` 目录，在 Codex 中说「请用 Gemini 按 `$demo-explainer` 写一句话，表达从 10 人增至 25 人，绝对增量是 15 人。请保留三个数值和单位，按默认方式验收」。

返工回放从一份已有的合成首稿开始。来源记载「这项前瞻性队列研究随访持续 19 天」，首稿写成 90 天。测试经 CLI 验证单次替换及拼回原稿，Codex 经 MCP 的返工调用在隔离环境需要审批。

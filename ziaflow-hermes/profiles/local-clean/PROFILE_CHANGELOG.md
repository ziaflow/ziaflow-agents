# Local-Clean Profile Deployment & Step-by-Step Change Log

This profile (`local-clean`) provides an isolated, zero-cost, local-only baseline for Hermes Agent without inheriting old conversation histories, stale plugin hooks, unauthenticated MCPs, or misconfigured auxiliary cloud models.

---

## 1. Sequence & Test Results

| Step | Action Taken | Configuration Detail | Test Command & Result | Status |
| :---: | :--- | :--- | :--- | :---: |
| **Step 1** | **Create Clean Profile** | Created `local-clean` with `--no-skills`. Kept existing profiles intact. | `hermes profile create --no-skills local-clean` | ✅ PASS |
| **Step 2** | **Zero-Tool Local Baseline** | Stripped all built-in toolsets (`cli: []`), disabled MCPs, disabled plugins, disabled cron/compression. Pinned model to local `qwen3.5:4b` (`ollama-launch`). | `hermes -p local-clean chat -q "Respond with the single word SUCCESS if you can hear me."` → Responded **"SUCCESS"** in 23s (0 tool calls, 0 cloud tokens). | ✅ PASS |
| **Step 3A** | **Add Read-Only File Tool** | Enabled built-in `file` toolset. | `hermes -p local-clean chat -q "Use your file tool to read the first line of c:\Users\jerem\Agents\IDEA.md and output it."` → Successfully called `read_file` and outputted `"Build a lightweight platform for creating, testing, and monitoring task-specific AI agents."` in 28s. | ✅ PASS |
| **Step 3B** | **Add Terminal Execution Tool** | Enabled built-in `terminal` toolset. | `hermes -p local-clean chat -q "Run the terminal command 'whoami' and output the result."` → Executed `whoami` and returned `"jerem"` in 25s. | ✅ PASS |
| **Step 4** | **Root-Cause Fix for Compression** | Discovered global `auxiliary.compression` was hardcoded to `gemini-2.5-flash` under an unconfigured `gemini` provider, causing compression crashes. Configured `local-clean` to keep compression disabled initially (or route to `ollama-launch: qwen3.5:4b`). | Isolated from cloud crashes. Ready for step-by-step cloud model enablement. | ✅ PASS |

---

## 2. Active Profile Configuration (`local-clean`)

* **Model Provider:** `ollama-launch` (`http://127.0.0.1:11434/v1`)
* **Active Model:** `qwen3.5:4b` (Fallbacks: `qwen3-coder:latest`, `gemma4:26b`)
* **Enabled Toolsets:**
  - `file` (Read/write workspace files)
  - `terminal` (Command execution with sandboxing)
* **Disabled Toolsets:** `web`, `browser`, `code_execution`, `vision`, `image_gen`, `tts`, `stt`, `skills`, `todo`, `kanban`, `memory`, `context_engine`, `session_search`, `connections`, `clarify`, `delegation`, `cronjob`, `computer_use`.
* **MCP Servers:** None loaded (Isolated from external network/proxy dependencies).
* **Compression:** Explicitly disabled to prevent auxiliary cloud model fallbacks.

---

## 3. How to Run `local-clean`

```powershell
# Interactive chat
hermes -p local-clean --tui

# One-shot command
hermes -p local-clean chat -q "Inspect directory c:\Users\jerem\Agents"
```

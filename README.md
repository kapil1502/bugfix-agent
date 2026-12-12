# bugfix-harness (v1)

A sandboxed execution harness for repository bug-fixing agents.

This project separates **LLM reasoning** from **deterministic runtime control**: the model proposes tool calls, while a strict Python harness enforces workspace containment, file-size budgets, and typed tool dispatch.

---

## Current Scope (v1)

v1 implements the core filesystem boundary and two read/write tools—without shell execution or an autonomous LLM loop yet—so security and path invariants are verified first.

### Implemented
- **Workspace Containment (`RepoHarness.resolve_path`)**: Blocks path traversal (`../`), absolute paths, and access to sensitive paths (`.git`, `.env`, `.venv`, `__pycache__`).
- **Line-Numbered File Inspection (`read_file`)**: Reads UTF-8 files with 1-based line numbers and optional line-range slicing (`start_line`, `end_line`) to keep future LLM context bounded.
- **Size-Bounded File Writes (`write_file`)**: Writes files inside the workspace while enforcing `max_file_bytes` (default: 50 KB).
- **Strict Tool Dispatch (`execute_tool`)**: Exposes JSON-compatible tool schemas (`TOOL_SCHEMAS`) and rejects unregistered tool names.
- **Sample Target & Harness Tests**: Includes a minimal buggy target (`sample_repo/`) and unit tests verifying harness boundaries (`tests/test_harness.py`).

### Planned Next
- **v2**: Add `list_files` / `search_text` and targeted patch edits (`replace_in_file`) to avoid full-file rewrites.
  - **Why `list_files` and `search_text` are needed**: Without discovery tools, an agent has to guess file paths and line locations blindly, leading to wasted steps, missed modules, and avoidable errors. `list_files` maps the allowed workspace layout, while `search_text` narrows matches to exact files and lines before reading or editing.
- **v3**: Add an allowlisted, timeout-bounded `run_tests` verification tool (`pytest`).
- **v4**: Connect the bounded agent loop (`think -> act -> observe`), step/token budgets, and an evaluation suite.

---

## Limitations in Current Structure (v1)

- **Whole-Repo / Blind File Inspection Pressure**: With only `read_file` and `write_file`—and no `list_files` or `search_text` tool yet—an LLM has to guess filenames or read through whole repository files across turns just to locate where a symbol, function, or bug lives.
- **Context Window & Token Bloat**: Reading large files repeatedly or across every step fills the context window quickly, increasing latency and token cost while crowding out relevant details.
- **Full-File Rewrite Risk via `write_file`**: Updating a file with `write_file` requires sending the entire file content, which raises token usage and increases the chance of accidental edits or omissions in untouched lines.
- **No Execution or Search Feedback Yet**: v1 does not yet include test execution (`run_tests`) or repository search (`search_text`), so the agent cannot automatically verify whether a file edit fixes the bug or breaks existing behavior.

---

## Project Structure

```text
bugfix-agent/
├── pyproject.toml
├── README.md
├── src/
│   └── bugfix_harness/
│       ├── __init__.py
│       ├── config.py        # Immutable harness limits and denied paths
│       ├── harness.py       # Path containment, read_file, and write_file
│       └── tools.py         # Tool schemas and strict v1 tool dispatcher
├── sample_repo/
│   ├── discount.py          # Sample buggy module for agent evaluation
│   └── tests/
│       └── test_discount.py # Failing test reproducing the sample bug
└── tests/
    └── test_harness.py      # Unit tests for harness guardrails and tool dispatch
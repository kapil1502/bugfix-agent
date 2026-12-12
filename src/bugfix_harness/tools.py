from typing import Any
from bugfix_harness.harness import RepoHarness


# v1 exposes ONLY read_file and write_file.
TOOL_SCHEMAS: list[dict[str, Any]] = [
    {
        "name": "read_file",
        "description": "Read a file inside the workspace with 1-based line numbers.",
        "parameters": {
            "type": "object",
            "properties": {
                "rel_path": {"type": "string", "description": "Relative path inside workspace"},
                "start_line": {"type": "integer", "description": "1-based start line", "default": 1},
                "end_line": {"type": "integer", "description": "Optional inclusive 1-based end line"},
            },
            "required": ["rel_path"],
        },
    },
    {
        "name": "write_file",
        "description": "Write UTF-8 text content to a file inside the workspace.",
        "parameters": {
            "type": "object",
            "properties": {
                "rel_path": {"type": "string", "description": "Relative path inside workspace"},
                "content": {"type": "string", "description": "Full file text to write"},
            },
            "required": ["rel_path", "content"],
        },
    },
]


def execute_tool(harness: RepoHarness, tool_name: str, arguments: dict[str, Any]) -> str:
    if tool_name == "read_file":
        return harness.read_file(
            rel_path=arguments["rel_path"],
            start_line=arguments.get("start_line", 1),
            end_line=arguments.get("end_line"),
        )
    if tool_name == "write_file":
        return harness.write_file(
            rel_path=arguments["rel_path"],
            content=arguments["content"],
        )
    raise ValueError(f"Unsupported tool in v1: {tool_name}")
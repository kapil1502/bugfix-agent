from pathlib import Path
import pytest

from bugfix_harness import HarnessConfig, RepoHarness, WorkspaceBoundaryError, execute_tool


def test_read_and_write_within_workspace(tmp_path: Path):
    harness = RepoHarness(HarnessConfig(workspace_dir=tmp_path))
    msg = execute_tool(harness, "write_file", {"rel_path": "notes.txt", "content": "alpha\nbeta\n"})
    assert "Wrote" in msg
    assert harness.read_file("notes.txt", start_line=2, end_line=2) == "2: beta"


def test_blocks_path_traversal_and_env(tmp_path: Path):
    harness = RepoHarness(HarnessConfig(workspace_dir=tmp_path))
    with pytest.raises(WorkspaceBoundaryError):
        harness.read_file("../outside.txt")
    with pytest.raises(WorkspaceBoundaryError):
        harness.write_file(".env", "SECRET=123")


def test_rejects_unknown_tool(tmp_path: Path):
    harness = RepoHarness(HarnessConfig(workspace_dir=tmp_path))
    with pytest.raises(ValueError, match="Unsupported tool in v1"):
        execute_tool(harness, "run_shell", {"cmd": "ls"})
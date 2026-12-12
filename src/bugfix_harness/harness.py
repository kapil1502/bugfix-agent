from pathlib import Path
from bugfix_harness.config import HarnessConfig


class WorkspaceBoundaryError(PermissionError):
    """Raised when a path escapes or violates workspace boundaries."""


class RepoHarness:
    """Enforces path containment and size limits for file read/write operations."""

    def __init__(self, config: HarnessConfig) -> None:
        self.root = config.workspace_dir.resolve()
        self.config = config

    def resolve_path(self, rel_path: str) -> Path:
        if not rel_path or Path(rel_path).is_absolute():
            raise WorkspaceBoundaryError(f"Path must be relative to workspace: {rel_path!r}")

        candidate = (self.root / rel_path).resolve()
        if candidate == self.root or self.root not in candidate.parents:
            raise WorkspaceBoundaryError(f"Path escapes workspace: {rel_path}")

        rel_parts = candidate.relative_to(self.root).parts
        if any(part in self.config.denied_dirs or part.startswith(".git") for part in rel_parts):
            raise WorkspaceBoundaryError(f"Access to restricted directory denied: {rel_path}")
        if any(part in self.config.denied_names or part.startswith(".env") for part in rel_parts):
            raise WorkspaceBoundaryError(f"Access to restricted file denied: {rel_path}")

        return candidate

    def read_file(self, rel_path: str, start_line: int = 1, end_line: int | None = None) -> str:
        path = self.resolve_path(rel_path)
        if not path.is_file():
            raise FileNotFoundError(f"File not found: {rel_path}")

        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        start_idx = max(start_line - 1, 0)
        end_idx = len(lines) if end_line is None else min(end_line, len(lines))
        if start_idx >= end_idx:
            return ""

        return "\n".join(f"{i + 1}: {lines[i]}" for i in range(start_idx, end_idx))

    def write_file(self, rel_path: str, content: str) -> str:
        path = self.resolve_path(rel_path)
        encoded = content.encode("utf-8")
        if len(encoded) > self.config.max_file_bytes:
            raise ValueError(
                f"Content size ({len(encoded)} bytes) exceeds max_file_bytes ({self.config.max_file_bytes})"
            )

        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return f"Wrote {len(encoded)} bytes to {rel_path}"
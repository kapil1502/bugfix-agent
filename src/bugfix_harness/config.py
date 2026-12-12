from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class HarnessConfig:
    workspace_dir: Path
    max_file_bytes: int = 50_000
    denied_names: tuple[str, ...] = (".env",)
    denied_dirs: tuple[str, ...] = (".git", ".venv", "venv", "__pycache__")
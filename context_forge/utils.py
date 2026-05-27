"""Shared utility functions."""

import hashlib
from pathlib import Path
from datetime import datetime


def get_output_dir(project_root: str) -> Path:
    """Get/create the .context-forge output directory inside a project."""
    out = Path(project_root) / ".context-forge"
    out.mkdir(exist_ok=True)
    return out


def file_hash(path: str) -> str:
    """Return a short MD5 hash of file contents."""
    h = hashlib.md5(Path(path).read_bytes()).hexdigest()
    return h[:12]


def timestamp() -> str:
    """Current timestamp string."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def human_size(n_bytes: int) -> str:
    """Convert bytes to human-readable size."""
    for unit in ("B", "KB", "MB", "GB"):
        if n_bytes < 1024:
            return f"{n_bytes:.1f} {unit}"
        n_bytes /= 1024
    return f"{n_bytes:.1f} TB"

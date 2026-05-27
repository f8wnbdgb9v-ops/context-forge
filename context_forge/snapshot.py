"""Snapshot manager - create compact code snapshots for AI context."""

import os
from pathlib import Path
from datetime import datetime

from .utils import get_output_dir, human_size

# File extensions to include in snapshots
SOURCE_EXTENSIONS = {
    ".py", ".js", ".ts", ".tsx", ".jsx", ".go", ".rs", ".java",
    ".rb", ".c", ".cpp", ".h", ".hpp", ".cs", ".swift", ".kt",
    ".sql", ".graphql", ".proto",
}

CONFIG_EXTENSIONS = {
    ".toml", ".yaml", ".yml", ".json", ".ini", ".cfg", ".env",
    ".xml", ".gradle",
}

TEXT_FILES = {
    "Makefile", "Dockerfile", "docker-compose.yml", "docker-compose.yaml",
    "CMakeLists.txt", ".gitignore", ".dockerignore",
}

MAX_FILE_SIZE = 100_000  # skip files > 100KB
MAX_SNAPSHOT_SIZE = 500_000  # cap total snapshot at ~500KB


def _should_include(path: Path) -> bool:
    """Check if a file should be included in snapshot."""
    if path.name.startswith(".") and path.name not in TEXT_FILES:
        if path.suffix not in CONFIG_EXTENSIONS:
            return False
    if path.suffix in SOURCE_EXTENSIONS or path.suffix in CONFIG_EXTENSIONS:
        return True
    if path.name in TEXT_FILES:
        return True
    return False


def create(project_root: str, label: str | None = None) -> Path:
    """Create a snapshot of the project's source files.

    Returns the path to the snapshot file.
    """
    root = Path(project_root).resolve()
    out_dir = get_output_dir(root)
    snap_dir = out_dir / "snapshots"
    snap_dir.mkdir(exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    label_part = f"_{label}" if label else ""
    filename = f"snapshot_{timestamp}{label_part}.md"
    snap_path = snap_dir / filename

    parts = []
    total_size = 0
    files_included = 0

    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [
            d for d in dirnames
            if d not in {"node_modules", "__pycache__", ".git", ".venv", "venv",
                         "dist", "build", ".eggs", ".mypy_cache", ".pytest_cache",
                         ".context-forge", "vendor", "target", ".idea", ".vscode"}
        ]

        for fname in sorted(filenames):
            fpath = Path(dirpath, fname)
            rel = fpath.relative_to(root)

            if not _should_include(fpath):
                continue

            try:
                if fpath.stat().st_size > MAX_FILE_SIZE:
                    continue
                content = fpath.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue

            # Determine language hint
            ext_lang_map = {
                ".py": "python", ".js": "javascript", ".ts": "typescript",
                ".tsx": "tsx", ".jsx": "jsx", ".go": "go", ".rs": "rust",
                ".java": "java", ".rb": "ruby", ".c": "c", ".cpp": "cpp",
                ".sql": "sql", ".toml": "toml", ".yaml": "yaml", ".yml": "yaml",
                ".json": "json", ".xml": "xml", ".proto": "protobuf",
            }
            lang = ext_lang_map.get(fpath.suffix, "")

            block = f"### `{rel}`\n\n```{lang}\n{content}\n```\n"
            block_size = len(block.encode("utf-8"))

            if total_size + block_size > MAX_SNAPSHOT_SIZE:
                parts.append(f"\n> Snapshot truncated at {files_included} files ({human_size(total_size)}). "
                             f"Remaining files omitted due to size limit.\n")
                break

            parts.append(block)
            total_size += block_size
            files_included += 1
        else:
            continue
        break

    header = f"# Code Snapshot: {root.name}\n\n"
    header += f"**Created:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
    header += f"**Files:** {files_included} | **Size:** {human_size(total_size)}\n\n"
    header += "---\n\n"

    snap_path.write_text(header + "\n".join(parts), encoding="utf-8")
    return snap_path

"""Project scanner - analyze directory structure and detect tech stack."""

import os
from pathlib import Path
from dataclasses import dataclass, field

# Directories/files to skip during scanning
SKIP_DIRS = {
    "node_modules", "__pycache__", ".git", ".venv", "venv", "env",
    "dist", "build", ".eggs", ".tox", ".mypy_cache", ".pytest_cache",
    "vendor", "target", ".idea", ".vscode", "__snapshots__",
    ".next", ".nuxt", "coverage", ".coverage", "htmlcov",
}

CONFIG_FILES = {
    "package.json": "Node.js",
    "pyproject.toml": "Python",
    "setup.py": "Python",
    "requirements.txt": "Python",
    "Pipfile": "Python",
    "Cargo.toml": "Rust",
    "go.mod": "Go",
    "pom.xml": "Java",
    "build.gradle": "Java",
    "Gemfile": "Ruby",
    "composer.json": "PHP",
    "CMakeLists.txt": "C/C++",
    "tsconfig.json": "TypeScript",
    "Dockerfile": "Docker",
    "docker-compose.yml": "Docker",
    "docker-compose.yaml": "Docker",
    "Makefile": "Make",
    ".github/workflows": "GitHub Actions",
}

FRAMEWORK_MARKERS = {
    "django": "Django",
    "flask": "Flask",
    "fastapi": "FastAPI",
    "express": "Express",
    "next": "Next.js",
    "react": "React",
    "vue": "Vue.js",
    "angular": "Angular",
    "spring": "Spring",
    "laravel": "Laravel",
    "rails": "Rails",
}

ENTRY_FILES = {
    "main.py", "app.py", "server.py", "manage.py",
    "index.js", "index.ts", "main.js", "main.ts",
    "app.js", "app.ts", "server.js", "server.ts",
    "main.go", "main.rs",
    "App.tsx", "App.jsx",
}


@dataclass
class ProjectInfo:
    """Result of scanning a project directory."""
    root: str
    name: str
    languages: list[str] = field(default_factory=list)
    frameworks: list[str] = field(default_factory=list)
    entry_files: list[str] = field(default_factory=list)
    total_files: int = 0
    total_lines: int = 0
    file_tree: str = ""
    config_files_found: list[str] = field(default_factory=list)

    def summary(self) -> str:
        """Generate a compact text summary for AI context."""
        lines = [
            f"# Project: {self.name}",
            "",
            f"**Languages:** {', '.join(self.languages) or 'Unknown'}",
            f"**Frameworks:** {', '.join(self.frameworks) or 'None detected'}",
            f"**Files:** {self.total_files} | **Lines:** {self.total_lines}",
        ]
        if self.entry_files:
            lines.append(f"**Entry points:** {', '.join(self.entry_files)}")
        if self.config_files_found:
            lines.append(f"**Config:** {', '.join(self.config_files_found)}")
        lines.extend(["", "## Directory Structure", "", "```", self.file_tree, "```"])
        return "\n".join(lines)


def scan(project_root: str, max_depth: int = 3, max_files: int = 500) -> ProjectInfo:
    """Scan a project directory and return structured info."""
    root = Path(project_root).resolve()
    info = ProjectInfo(root=str(root), name=root.name)

    tree_lines = []
    file_count = 0
    line_count = 0

    for dirpath, dirnames, filenames in os.walk(root):
        # Prune skipped directories
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]

        rel_dir = Path(dirpath).relative_to(root)
        depth = len(rel_dir.parts)

        if depth > max_depth:
            dirnames.clear()
            continue

        # Build tree prefix
        indent = "  " * depth
        dir_label = rel_dir.name if depth > 0 else root.name

        if depth <= max_depth and dirnames or filenames:
            if depth > 0:
                tree_lines.append(f"{indent}{dir_label}/")

        sub_indent = "  " * (depth + 1)
        for fname in sorted(filenames):
            if file_count >= max_files:
                break
            file_count += 1
            tree_lines.append(f"{sub_indent}{fname}")

            rel_path = str(rel_dir / fname) if depth > 0 else fname

            # Detect config files
            for cfg, tech in CONFIG_FILES.items():
                if fname == cfg or rel_path.startswith(cfg):
                    if tech not in info.languages:
                        info.languages.append(tech)
                    info.config_files_found.append(fname)

            # Detect entry files
            if fname in ENTRY_FILES:
                info.entry_files.append(rel_path)

            # Detect frameworks from config content (quick scan)
            if fname in ("package.json", "requirements.txt", "pyproject.toml"):
                try:
                    content = Path(dirpath, fname).read_text(encoding="utf-8", errors="ignore")
                    for marker, fw_name in FRAMEWORK_MARKERS.items():
                        if marker in content.lower() and fw_name not in info.frameworks:
                            info.frameworks.append(fw_name)
                except OSError:
                    pass

            # Count lines for source files
            if fname.endswith((".py", ".js", ".ts", ".tsx", ".jsx", ".go", ".rs", ".java", ".rb", ".c", ".cpp", ".h")):
                try:
                    with open(Path(dirpath, fname), "r", encoding="utf-8", errors="ignore") as f:
                        line_count += sum(1 for _ in f)
                except OSError:
                    pass

    info.total_files = file_count
    info.total_lines = line_count
    info.file_tree = "\n".join(tree_lines)
    return info

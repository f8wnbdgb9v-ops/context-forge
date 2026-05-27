"""context-forge CLI - Main entry point."""

import click
from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from . import __version__
from .scanner import scan
from .snapshot import create as create_snapshot
from .decisions import add as add_decision, list_decisions, init as init_decisions
from .diff_context import diff_and_save

console = Console()


@click.group()
@click.version_option(__version__)
def main():
    """context-forge: Generate structured project context for AI coding workflows."""


@main.command()
@click.argument("project_path", default=".", type=click.Path(exists=True))
@click.option("--max-depth", "-d", default=3, help="Max directory depth to scan.")
@click.option("--output", "-o", type=click.Path(), help="Save output to file.")
def init(project_path: str, max_depth: int, output: str | None):
    """Scan a project and generate initial context summary."""
    project_path = str(Path(project_path).resolve())
    console.print(f"[bold]Scanning:[/] {project_path}")

    info = scan(project_path, max_depth=max_depth)
    summary = info.summary()

    console.print(Panel(summary, title="Project Context", border_style="green"))

    # Save to .context-forge/
    from .utils import get_output_dir
    out_dir = get_output_dir(project_path)
    context_file = out_dir / "PROJECT_CONTEXT.md"
    context_file.write_text(summary, encoding="utf-8")
    console.print(f"\n[green]Saved:[/] {context_file}")

    if output:
        Path(output).write_text(summary, encoding="utf-8")
        console.print(f"[green]Saved:[/] {output}")


@main.command()
@click.argument("project_path", default=".", type=click.Path(exists=True))
@click.option("--label", "-l", help="Optional label for this snapshot.")
def snapshot(project_path: str, label: str | None):
    """Create a code snapshot for AI context."""
    project_path = str(Path(project_path).resolve())
    console.print(f"[bold]Creating snapshot:[/] {project_path}")

    path = create_snapshot(project_path, label=label)

    size = path.stat().st_size
    console.print(f"[green]Snapshot saved:[/] {path}")
    console.print(f"  Size: {size:,} bytes")


@main.command("decisions")
@click.argument("project_path", default=".", type=click.Path(exists=True))
def decisions_list(project_path: str):
    """List all architecture decisions."""
    project_path = str(Path(project_path).resolve())
    entries = list_decisions(project_path)

    if not entries:
        console.print("[yellow]No decisions recorded yet.[/]")
        console.print("Add one: context-forge decision add \"Title\" \"Description\"")
        return

    table = Table(title="Architecture Decisions")
    table.add_column("Title", style="bold")
    table.add_column("Preview", style="dim")

    for d in entries:
        preview = d["body"][:80] + "..." if len(d["body"]) > 80 else d["body"]
        table.add_row(d["title"], preview)

    console.print(table)


@main.command("decision-add")
@click.argument("project_path", default=".", type=click.Path(exists=True))
@click.argument("title")
@click.argument("body")
def decision_add(project_path: str, title: str, body: str):
    """Add an architecture decision entry."""
    project_path = str(Path(project_path).resolve())
    add_decision(project_path, title, body)
    console.print(f"[green]Decision added:[/] {title}")


@main.command()
@click.argument("old_snapshot", type=click.Path(exists=True))
@click.argument("new_snapshot", type=click.Path(exists=True))
def diff(old_snapshot: str, new_snapshot: str):
    """Compare two snapshots and generate change summary."""
    console.print("[bold]Generating diff context...[/]")
    path = diff_and_save(old_snapshot, new_snapshot)
    console.print(f"[green]Diff saved:[/] {path}")


if __name__ == "__main__":
    main()

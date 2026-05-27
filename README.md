# context-forge

Generate and maintain structured project context for AI coding workflows.

Stop re-explaining your project to AI every conversation. `context-forge` scans your codebase and produces compact, structured context files you can feed to any AI assistant.

## The Problem

When using AI coding assistants (Claude, GPT, Cursor, etc.), you spend significant time and tokens on:

- Re-explaining your project structure in every new conversation
- Describing architecture decisions that were already made
- Providing code context that the AI can't find on its own
- Managing long conversations that eventually lose earlier context

## The Solution

`context-forge` generates structured markdown files that carry your project's knowledge across conversations:

```
your-project/
  .context-forge/
    PROJECT_CONTEXT.md      # Project structure, tech stack, entry points
    DECISIONS.md            # Architecture decision log
    snapshots/
      snapshot_20260527.md  # Full code snapshot
      diff_20260527.md      # What changed between snapshots
```

## Install

```bash
pip install context-forge
```

Or run from source:

```bash
git clone https://github.com/yourname/context-forge.git
cd context-forge
pip install -e .
```

## Usage

### Scan your project

```bash
# Scan current directory
context-forge init

# Scan a specific project
context-forge init /path/to/project

# Save to custom location
context-forge init /path/to/project -o project-context.md
```

Output example:
```
# Project: my-app

**Languages:** Python, TypeScript
**Frameworks:** FastAPI, React
**Files:** 142 | **Lines:** 8,320
**Entry points:** main.py, app.tsx
**Config:** pyproject.toml, package.json

## Directory Structure

  src/
    api/
      routes.py
      models.py
    frontend/
      App.tsx
      index.tsx
```

### Create a code snapshot

```bash
# Snapshot current code state
context-forge snapshot

# With a label
context-forge snapshot -l "before-refactor"
```

Snapshots capture all source files into a single markdown file, capped at ~500KB.

### Compare snapshots

```bash
context-forge diff old-snapshot.md new-snapshot.md
```

Generates a unified diff summary showing added, removed, and modified files.

### Track decisions

```bash
# Add a decision
context-forge decision-add . "Use FastAPI over Flask" "We chose FastAPI for async support and automatic OpenAPI docs."

# List decisions
context-forge decisions
```

## Workflow Integration

### Start a new AI conversation

```bash
# 1. Scan project
context-forge init

# 2. Create snapshot
context-forge snapshot

# 3. Paste into AI chat
cat .context-forge/PROJECT_CONTEXT.md
cat .context-forge/snapshots/snapshot_*.md | head -2000
cat .context-forge/DECISIONS.md
```

### After making changes

```bash
# Snapshot before
context-forge snapshot -l "before-feature"

# ... make changes ...

# Snapshot after
context-forge snapshot -l "after-feature"

# Generate diff
context-forge diff \
  .context-forge/snapshots/snapshot_*_before-feature.md \
  .context-forge/snapshots/snapshot_*_after-feature.md
```

## Why Markdown?

- Works with every AI assistant (Claude, ChatGPT, Cursor, Copilot)
- Human readable and git-friendly
- Easy to edit manually when needed
- No vendor lock-in

## Supported Languages

The scanner auto-detects project structure for:

Python, JavaScript, TypeScript, Go, Rust, Java, Ruby, C/C++, C#, Swift, Kotlin

Framework detection: Django, Flask, FastAPI, Express, Next.js, React, Vue.js, Angular, Spring, Laravel, Rails

## Configuration

No config files needed. The tool works out of the box.

For custom ignore patterns, add a `.context-forge-ignore` file (gitignore syntax):

```
# .context-forge-ignore
docs/**
*.test.py
test_*.py
```

## License

MIT

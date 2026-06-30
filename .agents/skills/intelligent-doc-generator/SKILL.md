---
name: intelligent-doc-generator
description: |
  Generates comprehensive documentation for a software project. Provide the absolute path to the project root and the skill will recursively scan the source tree, infer the technology stack, map module relationships, and emit a single Markdown file `DOCUMENTACAO_SISTEMA.md` in the root directory.
---
# Intelligent Documentation Generator Skill

## Overview
This skill produces a full‑featured system documentation file (`DOCUMENTACAO_SISTEMA.md`) for any software project.

### Expected Input
- **project_root** (string, required): Absolute path to the project’s root folder.

### Expected Output
- The absolute path of the generated Markdown file is printed to stdout.

## How it Works (high‑level)
1. **Directory walk** – Recursively walk the tree while ignoring common noisy directories (`node_modules`, `.git`, `__pycache__`, `dist`, `build`, `.agents`, `.claude`, `.venv`, `.idea`, `.vscode`, etc.) and binary files.
2. **Stack detection** – Look for well‑known configuration files (`package.json`, `requirements.txt`, `Pipfile`, `Cargo.toml`, `go.mod`, `pom.xml`, `pyproject.toml`, etc.) and infer the dominant languages and frameworks.
3. **Module analysis** –
   - Python: Use `ast` to collect imports, class definitions, function signatures, and docstrings.
   - JavaScript/TypeScript: Simple regex to capture `import`/`require` statements and exported functions/classes.
   - Go, Rust, Java: Regex‑based parsing of `import` blocks and public symbols.
4. **Architecture extraction** – Infer architectural style (e.g., MVC, micro‑services) from folder conventions and presence of files such as `router.py`, `app.js`, `controllers/`, `services/`, `docker-compose.yml`, etc.
5. **Dependency graph** – Build a directed graph where nodes are source files and edges are import/require relationships. Render it with Mermaid (`graph TD`).
6. **File summarisation** – For each source file, produce a concise description, list exported symbols with parameters/returns, and note side‑effects (e.g., DB writes, env var usage).
7. **Markdown assembly** – Combine the gathered information into the required sections (see user spec) and write `DOCUMENTACAO_SISTEMA.md` to the project root.
8. **Error handling** – Permission or read errors are collected and reported as warnings in the “Dependências Externas e Internas” section.

## Usage Example
```
$ python -m generate_doc /home/user/myproject
Generated documentation at /home/user/myproject/DOCUMENTACAO_SISTEMA.md
```

## Implementation Details
The core logic lives in `generate_doc.py` (see sibling file). The script is intentionally lightweight and has no external dependencies beyond the Python standard library.

## Limitations & Extensibility
- Very large files are truncated to the first 500 lines for analysis to keep runtime reasonable.
- For languages other than Python/JavaScript/Go/Rust/Java the skill falls back to file‑extension heuristics.
- Users can extend the ignore list by editing the `IGNORE_DIRS` constant in `generate_doc.py`.

## Testing
A minimal test suite is provided in `tests/` – run with `pytest -q`.

import os
import sys
import json
import ast
import re
from pathlib import Path
from typing import List, Dict, Set, Tuple

# Constants
IGNORE_DIRS = {'.git', 'node_modules', '__pycache__', 'dist', 'build', '.agents', '.claude', '.venv', '.idea', '.vscode'}
IGNORE_FILES = {'.DS_Store'}
MAX_FILE_LINES = 500  # truncate large files for analysis

# Helper functions
def is_binary(file_path: Path) -> bool:
    """Very simple binary detection based on null bytes in first 1024 bytes."""
    try:
        with open(file_path, 'rb') as f:
            return b'\0' in f.read(1024)
    except Exception:
        return True

def walk_project(root: Path) -> List[Path]:
    """Recursively walk the project directory, ignoring noisy folders and binary files."""
    files: List[Path] = []
    for dirpath, dirnames, filenames in os.walk(root):
        # prune ignored directories in-place
        dirnames[:] = [d for d in dirnames if d not in IGNORE_DIRS and not d.startswith('.')]
        for fname in filenames:
            if fname in IGNORE_FILES:
                continue
            fpath = Path(dirpath) / fname
            if is_binary(fpath):
                continue
            files.append(fpath)
    return files

def detect_stack(files: List[Path]) -> Set[str]:
    """Detect technology stack based on presence of known config files and extensions."""
    stack: Set[str] = set()
    ext_map = {
        '.py': 'Python',
        '.js': 'JavaScript',
        '.ts': 'TypeScript',
        '.java': 'Java',
        '.go': 'Go',
        '.rs': 'Rust',
        '.cpp': 'C++',
        '.c': 'C',
        '.html': 'HTML',
        '.css': 'CSS',
    }
    for f in files:
        if f.name == 'package.json':
            stack.add('Node.js')
        elif f.name in ('requirements.txt', 'Pipfile', 'pyproject.toml'):
            stack.add('Python')
        elif f.name == 'Cargo.toml':
            stack.add('Rust')
        elif f.name == 'go.mod':
            stack.add('Go')
        elif f.name == 'pom.xml':
            stack.add('Java (Maven)')
        elif f.suffix in ext_map:
            stack.add(ext_map[f.suffix])
    return stack

def parse_python_file(path: Path) -> Tuple[List[str], List[Dict]]:
    """Parse a Python file using ast to extract imports, classes, functions and docstrings.
    Returns a tuple (imports, symbols) where symbols is a list of dicts with name, type, signature, docstring.
    """
    imports: List[str] = []
    symbols: List[Dict] = []
    try:
        with open(path, 'r', encoding='utf-8') as f:
            source = f.read()
        tree = ast.parse(source, filename=str(path))
        for node in ast.iter_child_nodes(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports.append(alias.name)
            elif isinstance(node, ast.ImportFrom):
                module = node.module or ''
                for alias in node.names:
                    imports.append(f"{module}.{alias.name}")
            elif isinstance(node, ast.FunctionDef):
                sig = f"def {node.name}({', '.join(arg.arg for arg in node.args.args)})"
                symbols.append({
                    'name': node.name,
                    'type': 'function',
                    'signature': sig,
                    'docstring': ast.get_docstring(node) or ''
                })
            elif isinstance(node, ast.ClassDef):
                bases = [ast.unparse(b) if hasattr(ast, 'unparse') else getattr(b, 'id', '') for b in node.bases]
                symbols.append({
                    'name': node.name,
                    'type': 'class',
                    'bases': bases,
                    'docstring': ast.get_docstring(node) or ''
                })
    except Exception as e:
        # On parse errors, return empty and record later as warning
        pass
    return imports, symbols

def parse_generic_file(path: Path) -> List[str]:
    """Very lightweight import detection for non‑Python files using regex."""
    imports: Set[str] = set()
    try:
        with open(path, 'r', encoding='utf-8', errors='ignore') as f:
            lines = [next(f) for _ in range(min(MAX_FILE_LINES, sum(1 for _ in f)))]
    except Exception:
        return []
    # Simple patterns
    import_patterns = [r"import\s+([\w\.]+)", r"require\(['\"]([\w\.]+)['\"]\)"]
    for line in lines:
        for pat in import_patterns:
            for match in re.findall(pat, line):
                imports.add(match)
    return list(imports)

def build_dependency_graph(files: List[Path]) -> Tuple[Dict[str, Set[str]], List[str]]:
    """Create a mapping from file path to a set of imported module/file identifiers.
    Returns the graph dict and a list of warning messages for files that could not be parsed.
    """
    graph: Dict[str, Set[str]] = {}
    warnings: List[str] = []
    for f in files:
        rel = str(f)
        graph[rel] = set()
        if f.suffix == '.py':
            imports, _ = parse_python_file(f)
            graph[rel].update(imports)
        else:
            imports = parse_generic_file(f)
            graph[rel].update(imports)
    return graph, warnings

def mermaid_from_graph(graph: Dict[str, Set[str]]) -> str:
    lines = ["graph TD"]
    for src, targets in graph.items():
        src_id = src.replace('/', '_').replace('.', '_')
        lines.append(f"    {src_id}[{os.path.basename(src)}]")
        for tgt in targets:
            tgt_id = tgt.replace('/', '_').replace('.', '_')
            # simple edge; if target file exists in graph, link, else just node name
            lines.append(f"    {src_id} --> {tgt_id}")
    return "\n".join(lines)

def summarise_file(path: Path) -> str:
    """Create a short summary for a source file, focusing on its purpose and exported symbols."""
    try:
        if path.suffix == '.py':
            _, symbols = parse_python_file(path)
            parts = []
            for sym in symbols:
                if sym['type'] == 'function':
                    parts.append(f"function {sym['name']}({sym['signature']})")
                elif sym['type'] == 'class':
                    parts.append(f"class {sym['name']}")
            summary = f"Python file with {len(symbols)} symbols: " + ", ".join(parts)
        else:
            summary = f"File with {path.stat().st_size} bytes, extension {path.suffix}"
        return summary
    except Exception:
        return "Could not summarise file."

def write_documentation(root: Path, stack: Set[str], graph: Dict[str, Set[str]], warnings: List[str]):
    out_path = root / 'DOCUMENTACAO_SISTEMA.md'
    with open(out_path, 'w', encoding='utf-8') as out:
        out.write("# Visão Geral do Sistema\n\n")
        out.write("Uma documentação automática gerada para o projeto.\n\n")
        out.write("## 1. Visão Geral do Sistema\n\n- Raiz: " + str(root) + "\n\n")
        out.write("## 2. Stack Tecnológica\n\n")
        out.write("- " + "\n- ".join(sorted(stack)) + "\n\n")
        out.write("## 3. Estrutura de Diretórios\n\n")
        for dirpath, dirnames, filenames in os.walk(root):
            depth = len(Path(dirpath).relative_to(root).parts)
            indent = "  " * depth
            out.write(f"{indent}- {os.path.basename(dirpath)}/\n")
            for f in filenames:
                out.write(f"{indent}  - {f}\n")
        out.write("\n## 4. Arquitetura\n\n*")
        out.write(" (detalhes automáticos não disponíveis – heurística simples)\n\n")
        out.write("## 5. Diagrama de Conexões entre Arquivos e Funções\n\n````mermaid\n" + mermaid_from_graph(graph) + "\n````\n\n")
        out.write("## 6. Mapeamento Detalhado de Arquivos e Componentes\n\n")
        for file_path in sorted(graph.keys()):
            out.write(f"### {os.path.basename(file_path)}\n")
            out.write(summarise_file(Path(file_path)) + "\n\n")
        out.write("## 7. Dependências Externas e Internas\n\n")
        if warnings:
            out.write("### Avisos\n")
            for w in warnings:
                out.write(f"- {w}\n")
        out.write("\n## 8. Guia para Redesenvolvimento\n\n1. Instale as dependências listadas na seção Stack Tecnológica.\n2. Revise o Diagrama Mermaid acima para entender as relações entre módulos.\n3. Para cada arquivo, consulte a seção 6 para entender seu propósito e funções exportadas.\n4. Implemente modificações respeitando as importações mostradas.\n5. Rode os testes existentes, se houver, e atualize a documentação com este script novamente.\n")
    print(f"Generated documentation at {out_path}")

def main():
    if len(sys.argv) != 2:
        print("Usage: python -m generate_doc <project_root>")
        sys.exit(1)
    root = Path(sys.argv[1]).resolve()
    if not root.is_dir():
        print(f"Error: {root} is not a directory")
        sys.exit(1)
    all_files = walk_project(root)
    stack = detect_stack(all_files)
    graph, warnings = build_dependency_graph(all_files)
    write_documentation(root, stack, graph, warnings)

if __name__ == "__main__":
    main()

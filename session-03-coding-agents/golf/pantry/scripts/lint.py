"""Project lint: no print() outside pantry/cli.py; public functions fully annotated."""
from __future__ import annotations

import ast
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    problems = []
    for path in sorted((ROOT / "pantry").rglob("*.py")):
        rel = path.relative_to(ROOT).as_posix()
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Name)
                and node.func.id == "print"
                and rel != "pantry/cli.py"
            ):
                problems.append(f"{rel}:{node.lineno}: print() outside cli.py")
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and not node.name.startswith("_"):
                args = node.args.posonlyargs + node.args.args + node.args.kwonlyargs
                if node.returns is None or any(a.annotation is None and a.arg not in {"self", "cls"} for a in args):
                    problems.append(f"{rel}:{node.lineno}: {node.name}() is not fully type-annotated")
    for problem in problems:
        print(problem)
    print("lint: OK" if not problems else f"lint: {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())

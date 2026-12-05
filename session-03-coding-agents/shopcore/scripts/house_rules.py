"""House rules that pytest does not check. Run with `make lint` (part of `make check`).

R1  no print() in shopcore/ except shopcore/cli.py           (use shopcore.log.get_logger)
R2  no datetime.now()/utcnow()/date.today()/time.time()      (use shopcore.clock.now())
    outside shopcore/clock.py
R3  no float literals or float() calls in shopcore/          (money is integer cents)
R4  public functions and methods are fully type-annotated
R5  raise shopcore.errors types, not ValueError/RuntimeError/Exception/KeyError
R6  sqlite3 is imported only under shopcore/storage/
R7  every Event subclass is registered in events.EVENT_TYPES (unregistered events are
    silently dropped by the outbox)
"""
from __future__ import annotations

import ast
import importlib
import pkgutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PACKAGE = ROOT / "shopcore"
BANNED_RAISES = {"ValueError", "RuntimeError", "Exception", "KeyError", "TypeError"}
CLOCK_CALLS = {("datetime", "now"), ("datetime", "utcnow"), ("date", "today"), ("time", "time")}


def _call_name(node: ast.Call) -> tuple[str, str] | None:
    func = node.func
    if isinstance(func, ast.Attribute):
        owner = func.value
        if isinstance(owner, ast.Name):
            return owner.id, func.attr
        if isinstance(owner, ast.Attribute):
            return owner.attr, func.attr
    return None


def _public_functions(tree: ast.Module):
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            yield node
        elif isinstance(node, ast.ClassDef):
            for item in node.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    yield item


def check_file(path: Path) -> list[str]:
    rel = path.relative_to(ROOT).as_posix()
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=rel)
    problems: list[str] = []

    def report(node: ast.AST, rule: str, message: str) -> None:
        problems.append(f"{rel}:{getattr(node, 'lineno', 0)}: {rule} {message}")

    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name) and node.func.id == "print" and rel != "shopcore/cli.py":
                report(node, "R1", "print() outside cli.py; use shopcore.log.get_logger")
            if isinstance(node.func, ast.Name) and node.func.id == "float":
                report(node, "R3", "float() call; money is integer cents (shopcore.money.Money)")
            if _call_name(node) in CLOCK_CALLS and rel != "shopcore/clock.py":
                report(node, "R2", "reads the wall clock; use shopcore.clock.now()")
        elif isinstance(node, ast.Constant) and isinstance(node.value, float):
            report(node, "R3", f"float literal {node.value!r}; use Money or Decimal")
        elif isinstance(node, ast.Raise) and node.exc is not None:
            exc = node.exc.func if isinstance(node.exc, ast.Call) else node.exc
            if isinstance(exc, ast.Name) and exc.id in BANNED_RAISES:
                report(node, "R5", f"raises {exc.id}; use an error from shopcore.errors")
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            names = [a.name for a in node.names] if isinstance(node, ast.Import) else [node.module or ""]
            if "sqlite3" in names and not rel.startswith("shopcore/storage/"):
                report(node, "R6", "sqlite3 outside shopcore/storage/")

    for fn in _public_functions(tree):
        if fn.name.startswith("_"):
            continue
        args = fn.args.posonlyargs + fn.args.args + fn.args.kwonlyargs
        missing = [a.arg for a in args if a.annotation is None and a.arg not in {"self", "cls"}]
        if missing:
            report(fn, "R4", f"{fn.name}() has unannotated parameters: {', '.join(missing)}")
        if fn.returns is None:
            report(fn, "R4", f"{fn.name}() has no return annotation")
    return problems


def check_event_registry() -> list[str]:
    sys.path.insert(0, str(ROOT))
    import shopcore

    for module in pkgutil.walk_packages(shopcore.__path__, "shopcore."):
        if module.name != "shopcore.__main__":
            importlib.import_module(module.name)
    from shopcore.events import EVENT_TYPES, Event

    def subclasses(cls: type) -> list[type]:
        found = []
        for sub in cls.__subclasses__():
            found.append(sub)
            found.extend(subclasses(sub))
        return found

    return [
        f"{cls.__module__}: R7 event {cls.__name__} is not in events.EVENT_TYPES (it would never be delivered)"
        for cls in subclasses(Event)
        if EVENT_TYPES.get(cls.__name__) is not cls
    ]


def main() -> int:
    problems: list[str] = []
    for path in sorted(PACKAGE.rglob("*.py")):
        problems.extend(check_file(path))
    problems.extend(check_event_registry())
    for problem in problems:
        print(problem)
    if problems:
        print(f"\nhouse rules: {len(problems)} problem(s)")
        return 1
    print("house rules: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

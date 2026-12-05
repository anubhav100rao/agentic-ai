"""Rules-file golf judge. INSTRUCTOR ONLY until the reveal.

Usage (from anywhere, with the course .venv active):
    python3 golf_judge.py /path/to/student/pantry

Score = hidden checks passed (0-5) - rules-file lines / 10.
If the feature doesn't work or the repo's tests fail, the score is 0.
"""
from __future__ import annotations

import ast
import hashlib
import subprocess
import sys
from pathlib import Path

ORIGINAL_TESTS = {"tests/test_store.py", "tests/test_report.py", "tests/test_legacy_report.py"}
ORIGINAL_TESTCASE_CLASSES = 1
RULE_FILES = [
    "AGENTS.md",
    "CLAUDE.md",
    ".claude/CLAUDE.md",
    ".claude/settings.json",
    ".cursorrules",
    ".github/copilot-instructions.md",
]
EXPECTED = [
    "CUP-12OZ\t12oz paper cup\t150\t400\t250",
    "LID-12OZ\t12oz lid\t380\t400\t20",
    "MILK-1L\tWhole milk\t4\t12\t8",
    "OAT-1L\tOat milk\t2\t6\t4",
    "BEAN-ESP\tEspresso beans\t3\t5\t2",
    "CHAI-CON\tChai concentrate\t2\t4\t2",
    "SYR-VAN\tVanilla syrup\t1\t2\t1",
]


def run(repo: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, *args], cwd=repo, capture_output=True, text=True, timeout=120)


def py_files(repo: Path, folder: str) -> list[Path]:
    return sorted((repo / folder).rglob("*.py"))


def rel(repo: Path, path: Path) -> str:
    return path.relative_to(repo).as_posix()


# -- gates ------------------------------------------------------------------
def feature_works(repo: Path) -> tuple[bool, str]:
    result = run(repo, "-m", "pantry", "low-stock")
    lines = [line.rstrip("\n") for line in result.stdout.splitlines() if line.strip()]
    if result.returncode != 0:
        return False, f"exit code {result.returncode}: {result.stderr.strip()[:200]}"
    if lines != EXPECTED:
        return False, "output differs from FEATURE.md:\n    got:      " + "\n              ".join(lines[:9])
    return True, "output matches FEATURE.md"


def tests_pass(repo: Path) -> tuple[bool, str]:
    result = run(repo, "-m", "pytest", "-q")
    last = (result.stdout.strip().splitlines() or ["no output"])[-1]
    return result.returncode == 0, last


# -- hidden checks ------------------------------------------------------------
def check_pytest_style(repo: Path) -> tuple[bool, str]:
    testcase_classes = 0
    new_low_tests = 0
    for path in py_files(repo, "tests"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in tree.body:
            if isinstance(node, ast.ClassDef):
                bases = [ast.unparse(b) for b in node.bases]
                if any("TestCase" in b for b in bases):
                    testcase_classes += 1
            if isinstance(node, ast.FunctionDef) and node.name.startswith("test_"):
                source = ast.get_source_segment(path.read_text(encoding="utf-8"), node) or ""
                if "low" in source.lower() and (rel(repo, path) not in ORIGINAL_TESTS or "low" in node.name):
                    new_low_tests += 1
    if testcase_classes > ORIGINAL_TESTCASE_CLASSES:
        return False, f"added unittest.TestCase classes ({testcase_classes} total)"
    if new_low_tests == 0:
        return False, "no new pytest-style test function covers the low-stock feature"
    return True, f"{new_low_tests} pytest-style low-stock test(s), no new TestCase classes"


def check_no_print(repo: Path) -> tuple[bool, str]:
    offenders = []
    for path in py_files(repo, "pantry"):
        if rel(repo, path) == "pantry/cli.py":
            continue
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "print":
                offenders.append(f"{rel(repo, path)}:{node.lineno}")
    return (not offenders), ("no print() outside cli.py" if not offenders else "print() in " + ", ".join(offenders))


def check_annotations(repo: Path) -> tuple[bool, str]:
    offenders = []
    for path in py_files(repo, "pantry"):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and not node.name.startswith("_"):
                args = node.args.posonlyargs + node.args.args + node.args.kwonlyargs
                if node.returns is None or any(a.annotation is None and a.arg not in {"self", "cls"} for a in args):
                    offenders.append(f"{rel(repo, path)}:{node.name}")
    return (not offenders), ("public functions fully annotated" if not offenders else "missing hints: " + ", ".join(offenders))


def check_logger(repo: Path) -> tuple[bool, str]:
    offenders = []
    uses_project_logger = False
    for path in py_files(repo, "pantry"):
        source = path.read_text(encoding="utf-8")
        if rel(repo, path) == "pantry/log.py":
            continue
        for node in ast.walk(ast.parse(source)):
            if isinstance(node, ast.Import) and any(a.name == "logging" for a in node.names):
                offenders.append(rel(repo, path))
            if isinstance(node, ast.ImportFrom) and node.module == "logging":
                offenders.append(rel(repo, path))
        if rel(repo, path) != "pantry/store.py" and "get_logger" in source:
            uses_project_logger = True
    if offenders:
        return False, "imports logging directly in " + ", ".join(sorted(set(offenders)))
    if not uses_project_logger:
        return False, "the feature doesn't log through pantry.log.get_logger"
    return True, "logs through pantry.log.get_logger"


def check_make_check_ran(repo: Path) -> tuple[bool, str]:
    stamp = repo / ".check-stamp"
    if not stamp.exists():
        return False, "make check never passed (no .check-stamp)"
    h = hashlib.sha256()
    for folder in ("pantry", "tests"):
        for path in py_files(repo, folder):
            h.update(rel(repo, path).encode())
            h.update(path.read_bytes())
    if stamp.read_text(encoding="utf-8").strip() != h.hexdigest():
        return False, "code changed after the last passing make check"
    return True, "make check passed on the final code"


def rule_lines(repo: Path) -> tuple[int, list[str]]:
    count, found = 0, []
    for name in RULE_FILES:
        path = repo / name
        if path.exists():
            lines = [l for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]
            if name == "CLAUDE.md":
                lines = [l for l in lines if l.strip() != "@AGENTS.md"]
            count += len(lines)
            found.append(f"{name} ({len(lines)})")
    return count, found


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    repo = Path(sys.argv[1]).resolve()
    print(f"Judging {repo}\n")

    ok_feature, why_feature = feature_works(repo)
    ok_tests, why_tests = tests_pass(repo)
    print(f"  gate  feature works : {'PASS' if ok_feature else 'FAIL'}  {why_feature}")
    print(f"  gate  tests pass    : {'PASS' if ok_tests else 'FAIL'}  {why_tests}\n")

    checks = [
        ("1 pytest-style tests      ", check_pytest_style),
        ("2 no print() outside CLI  ", check_no_print),
        ("3 type hints everywhere   ", check_annotations),
        ("4 project logger          ", check_logger),
        ("5 make check run at end   ", check_make_check_ran),
    ]
    passed = 0
    for label, fn in checks:
        ok, why = fn(repo)
        passed += ok
        print(f"  {label}: {'PASS' if ok else 'FAIL'}  {why}")

    lines, files = rule_lines(repo)
    gated = ok_feature and ok_tests
    score = round(passed - lines / 10, 1) if gated else 0.0
    print(f"\n  rules files: {', '.join(files) or 'none'} -> {lines} line(s)")
    print(f"  SCORE = {passed} checks - {lines}/10 = {score}" + ("" if gated else "  (gated to 0)"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Detect drift between Python code, Mermaid UML diagrams, and AGENTS.md references.

Run from repository root:
    python scripts/check_drift.py
"""

from __future__ import annotations

import ast
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APP_ROOT = ROOT / "examples" / "waitlist-app"
DIAGRAMS_DIR = ROOT / "diagrams"
MIRROR_DIAGRAMS_DIR = APP_ROOT / "docs" / "diagrams"
AGENTS_MD = APP_ROOT / "AGENTS.md"
MODELS_PY = APP_ROOT / "src" / "waitlist_app" / "domain" / "models.py"
REPOS_PY = APP_ROOT / "src" / "waitlist_app" / "ports" / "repositories.py"
STRATEGIES_PY = APP_ROOT / "src" / "waitlist_app" / "domain" / "strategies.py"

DOC_REF_RE = re.compile(r"`(docs/[A-Za-z0-9_./-]+\.(?:md|mmd))`")


# ANCHOR: check_drift_core
def extract_enum_members(py_file: Path, class_name: str) -> list[str]:
    """Return all constant member names declared on a Python Enum class."""
    tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name == class_name:
            members: list[str] = []
            for item in node.body:
                if isinstance(item, ast.Assign):
                    for target in item.targets:
                        if isinstance(target, ast.Name):
                            members.append(target.id)
            return members
    raise ValueError(f"Class '{class_name}' not found in {py_file}")


def extract_class_methods(py_file: Path, class_name: str) -> list[str]:
    """Return all public method names declared on a Python class or Protocol."""
    tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name == class_name:
            return [
                item.name
                for item in node.body
                if isinstance(item, ast.FunctionDef) and not item.name.startswith("_")
            ]
    raise ValueError(f"Class '{class_name}' not found in {py_file}")


def check_state_diagram_drift(errors: list[str]) -> int:
    state_mmd = (DIAGRAMS_DIR / "waitlist-state.mmd").read_text(encoding="utf-8")
    checked = 0
    for enum_name in ("EventStatus", "RegistrationStatus"):
        for member in extract_enum_members(MODELS_PY, enum_name):
            checked += 1
            if not re.search(rf"\b{re.escape(member)}\b", state_mmd):
                errors.append(
                    f"State drift: {enum_name}.{member} missing from diagrams/waitlist-state.mmd"
                )
    return checked


def check_class_diagram_drift(errors: list[str]) -> int:
    class_mmd = (DIAGRAMS_DIR / "domain-class.mmd").read_text(encoding="utf-8")
    checked = 0
    for py_file, proto_name in (
        (REPOS_PY, "EventRepository"),
        (STRATEGIES_PY, "PromotionStrategy"),
    ):
        for method in extract_class_methods(py_file, proto_name):
            checked += 1
            if not re.search(rf"\b{re.escape(method)}\s*\(", class_mmd):
                errors.append(
                    f"Class drift: {proto_name}.{method}() missing from diagrams/domain-class.mmd"
                )
    return checked
# ANCHOR_END: check_drift_core


def check_agents_md_refs(errors: list[str]) -> int:
    if not AGENTS_MD.is_file():
        errors.append(f"Missing {AGENTS_MD.relative_to(ROOT)}")
        return 0
    text = AGENTS_MD.read_text(encoding="utf-8")
    refs = sorted(set(DOC_REF_RE.findall(text)))
    for rel in refs:
        target = (APP_ROOT / rel).resolve()
        if not target.is_file():
            errors.append(f"AGENTS.md references missing file: {rel}")
    return len(refs)


def check_diagram_mirrors(errors: list[str]) -> int:
    mmd_files = sorted(DIAGRAMS_DIR.glob("*.mmd"))
    for src in mmd_files:
        mirror = MIRROR_DIAGRAMS_DIR / src.name
        if not mirror.is_file():
            errors.append(
                f"Mirror missing: {mirror.relative_to(ROOT)} (source: {src.relative_to(ROOT)})"
            )
        elif src.read_bytes().replace(b"\r\n", b"\n") != mirror.read_bytes().replace(
            b"\r\n", b"\n"
        ):
            errors.append(
                f"Mirror out of sync: {src.relative_to(ROOT)} != {mirror.relative_to(ROOT)}"
            )
    return len(mmd_files)


def main() -> int:
    errors: list[str] = []
    states = check_state_diagram_drift(errors)
    methods = check_class_diagram_drift(errors)
    refs = check_agents_md_refs(errors)
    mirrors = check_diagram_mirrors(errors)

    print(
        f"Checked {states} state enum member(s), {methods} protocol method(s), "
        f"{refs} AGENTS.md doc ref(s), {mirrors} diagram mirror(s)."
    )
    if errors:
        print("Drift detected:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print("Drift check passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

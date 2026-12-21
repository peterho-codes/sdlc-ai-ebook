"""Verify ebook integrity: SUMMARY links, mdBook {{#include}} anchors, and Mermaid mirrors.

Run from repository root:
    python scripts/verify_book.py
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EBOOK_SRC = ROOT / "ebook" / "src"
SUMMARY_PATH = EBOOK_SRC / "SUMMARY.md"
DIAGRAMS_DIR = ROOT / "diagrams"
EXAMPLE_DIAGRAMS_DIR = ROOT / "examples" / "waitlist-app" / "docs" / "diagrams"

SUMMARY_LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+\.md)\)")
INCLUDE_RE = re.compile(r"\{\{#include\s+([^}:\s]+)(?::([A-Za-z0-9_.-]+))?\s*\}\}")
ANCHOR_START_RE = re.compile(r"ANCHOR:\s*([A-Za-z0-9_.-]+)")
ANCHOR_END_RE = re.compile(r"ANCHOR_END:\s*([A-Za-z0-9_.-]+)")
LIST_ITEM_RE = re.compile(r"^(?:[-*+]|\d+\.)\s+\S")
NON_PROSE_PREV_RE = re.compile(r"^(?:\s*[-*+]|\s*\d+\.|>|\s+|\||<!--)")


def strip_html_comments(text: str) -> str:
    return re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)


def check_summary_links(errors: list[str]) -> int:
    if not SUMMARY_PATH.is_file():
        errors.append(f"Missing SUMMARY.md at {SUMMARY_PATH}")
        return 0

    content = strip_html_comments(SUMMARY_PATH.read_text(encoding="utf-8"))
    links = SUMMARY_LINK_RE.findall(content)
    for rel in links:
        target = (EBOOK_SRC / rel).resolve()
        if not target.is_file():
            errors.append(f"SUMMARY.md link target missing: {rel} ({target})")
    return len(links)


def extract_anchor_lines(target: Path, anchor: str) -> tuple[bool, bool, list[str]]:
    lines = target.read_text(encoding="utf-8").splitlines()
    found_start = False
    found_end = False
    captured: list[str] = []

    for line in lines:
        if not found_start:
            match = ANCHOR_START_RE.search(line)
            if match and match.group(1) == anchor:
                found_start = True
            continue

        match_end = ANCHOR_END_RE.search(line)
        if match_end and match_end.group(1) == anchor:
            found_end = True
            break
        captured.append(line)

    return found_start, found_end, captured


def check_includes(errors: list[str]) -> int:
    checked = 0
    for md_file in sorted(EBOOK_SRC.rglob("*.md")):
        content = md_file.read_text(encoding="utf-8")
        for match in INCLUDE_RE.finditer(content):
            checked += 1
            rel_path, anchor = match.group(1), match.group(2)
            target = (md_file.parent / rel_path).resolve()
            if not target.is_file():
                errors.append(
                    f"{md_file.relative_to(ROOT)}: missing include target '{rel_path}'"
                )
                continue

            if anchor:
                found_start, found_end, captured = extract_anchor_lines(target, anchor)
                if not found_start:
                    errors.append(
                        f"{md_file.relative_to(ROOT)}: anchor 'ANCHOR: {anchor}' not found in {rel_path}"
                    )
                elif not found_end:
                    errors.append(
                        f"{md_file.relative_to(ROOT)}: anchor 'ANCHOR_END: {anchor}' not found in {rel_path}"
                    )
                elif not any(line.strip() for line in captured):
                    errors.append(
                        f"{md_file.relative_to(ROOT)}: anchor '{anchor}' in {rel_path} is empty"
                    )
    return checked


def check_diagram_mirrors(errors: list[str]) -> int:
    if not DIAGRAMS_DIR.is_dir():
        errors.append(f"Missing diagrams directory: {DIAGRAMS_DIR}")
        return 0

    mmd_files = sorted(DIAGRAMS_DIR.glob("*.mmd"))
    for src in mmd_files:
        mirror = EXAMPLE_DIAGRAMS_DIR / src.name
        if not mirror.is_file():
            errors.append(
                f"Diagram mirror missing: {mirror.relative_to(ROOT)} (source: {src.relative_to(ROOT)})"
            )
            continue
        if src.read_bytes().replace(b"\r\n", b"\n") != mirror.read_bytes().replace(
            b"\r\n", b"\n"
        ):
            errors.append(
                f"Diagram mirror out of sync: {src.relative_to(ROOT)} != {mirror.relative_to(ROOT)}"
            )

    if EXAMPLE_DIAGRAMS_DIR.is_dir():
        src_names = {p.name for p in mmd_files}
        for mirror in sorted(EXAMPLE_DIAGRAMS_DIR.glob("*.mmd")):
            if mirror.name not in src_names:
                errors.append(
                    f"Orphan mirror diagram without root source: {mirror.relative_to(ROOT)}"
                )

    return len(mmd_files)


def check_list_spacing(errors: list[str]) -> None:
    """Require a blank line before Markdown lists so Pandoc never flattens them."""
    for md_file in sorted(EBOOK_SRC.glob("*.md")):
        lines = md_file.read_text(encoding="utf-8").splitlines()
        in_fence = False
        for idx, line in enumerate(lines, start=1):
            if line.lstrip().startswith("```"):
                in_fence = not in_fence
                continue
            if in_fence or idx == 1:
                continue
            prev = lines[idx - 2]
            if LIST_ITEM_RE.match(line) and prev.strip() and not NON_PROSE_PREV_RE.match(prev):
                errors.append(
                    f"{md_file.relative_to(ROOT)}:{idx}: missing blank line before list item"
                )


def main() -> int:
    errors: list[str] = []
    summary_count = check_summary_links(errors)
    include_count = check_includes(errors)
    diagram_count = check_diagram_mirrors(errors)
    check_list_spacing(errors)

    print(
        f"Checked {summary_count} SUMMARY link(s), "
        f"{include_count} include(s), "
        f"{diagram_count} Mermaid diagram mirror(s)."
    )
    if errors:
        print("Verification failed:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print("Book verification passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

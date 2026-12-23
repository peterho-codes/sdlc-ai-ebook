"""Build HTML, DRM-free EPUB, and DRM-free PDF editions from one source tree.

Works identically on Windows (using .tools/) and Linux CI (using PATH tools).

Usage:
    python scripts/build_book.py
    python scripts/build_book.py --formats html
    python scripts/build_book.py --formats html,epub,pdf
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
from html import escape as xml_escape
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import verify_book  # noqa: E402

EBOOK_DIR = ROOT / "ebook"
EBOOK_SRC = EBOOK_DIR / "src"
EBOOK_BUILD = EBOOK_DIR / "book"
DIAGRAMS_DIR = ROOT / "diagrams"
DIAGRAMS_RENDERED = DIAGRAMS_DIR / "rendered"
SRC_ASSETS = EBOOK_SRC / "assets"
SRC_DIAGRAMS_ASSETS = SRC_ASSETS / "diagrams"
SRC_FONTS_ASSETS = SRC_ASSETS / "fonts"
SRC_IMAGES_ASSETS = SRC_ASSETS / "images"
FONTS_SRC = EBOOK_DIR / "fonts"
IMAGES_SRC = EBOOK_DIR / "images"
THEME_DIR = EBOOK_DIR / "theme"
EPUB_CSS = THEME_DIR / "epub.css"
CALLOUTS_LUA = ROOT / "scripts" / "callouts.lua"
COVER_SRC = EBOOK_DIR / "cover.png"
LATEX_PREAMBLE = ROOT / "latex" / "preamble.tex"
SUMMARY_PATH = EBOOK_SRC / "SUMMARY.md"

TOOLS_BIN = ROOT / ".tools" / "bin"
TOOLS_MMDC = ROOT / ".tools" / "mermaid" / "node_modules" / ".bin"

SITE_BASE_URL = "https://peterho-codes.github.io/sdlc-ai-ebook"
REPO_BASE_URL = "https://github.com/peterho-codes/sdlc-ai-ebook"
BOOK_VERSION = "1.3.0"

SVG_ASSET_RE = re.compile(r"assets/diagrams/([A-Za-z0-9_.-]+)\.svg")
SUMMARY_ENTRY_RE = re.compile(r"\[([^\]]+)\]\(([^)]+\.md)\)")
DIAGRAM_IMG_RE = re.compile(r"!\[([^\]]*)\]\(assets/diagrams/([A-Za-z0-9_.-]+)\.svg\)")
RELATIVE_ASSET_IMG_RE = re.compile(r"!\[([^\]]*)\]\((assets/[^)]+)\)")
INLINE_COVER_RE = re.compile(r"!\[[^\]]*\]\(assets/cover\.png\)\s*")
EMPTY_SOURCES_RE = re.compile(
    r"(?:\n---\s*\n+)?\n#{2,3}\s+Sources\s*\n+(?=(?:\[\^[^\]]+\]:[^\n]*\n*)+\Z)"
)


def stage_cover_asset() -> Path | None:
    if not COVER_SRC.is_file():
        return None
    SRC_ASSETS.mkdir(parents=True, exist_ok=True)
    dest = SRC_ASSETS / "cover.png"
    shutil.copy2(COVER_SRC, dest)
    return dest


def stage_font_assets() -> list[Path]:
    if not FONTS_SRC.is_dir():
        return []
    SRC_FONTS_ASSETS.mkdir(parents=True, exist_ok=True)
    staged: list[Path] = []
    for ttf in sorted(FONTS_SRC.glob("*.ttf")):
        dest = SRC_FONTS_ASSETS / ttf.name
        shutil.copy2(ttf, dest)
        staged.append(ttf)
    return staged


def stage_image_assets() -> list[Path]:
    if not IMAGES_SRC.is_dir():
        return []
    SRC_IMAGES_ASSETS.mkdir(parents=True, exist_ok=True)
    staged: list[Path] = []
    for img in sorted(IMAGES_SRC.iterdir()):
        if img.is_file() and img.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp", ".svg"}:
            dest = SRC_IMAGES_ASSETS / img.name
            shutil.copy2(img, dest)
            staged.append(dest)
    return staged


def resolve_tool(name: str, local_candidates: list[Path]) -> str | None:
    """Prefer project-local .tools/ binaries, then fall back to PATH."""
    for candidate in local_candidates:
        if candidate.is_file():
            return str(candidate)
    return shutil.which(name)


def require_tool(name: str, local_candidates: list[Path]) -> str:
    resolved = resolve_tool(name, local_candidates)
    if resolved is None:
        raise RuntimeError(
            f"Required tool '{name}' not found. "
            "Run scripts/setup_local_tools.ps1 (Windows) or install it on PATH."
        )
    return resolved


def run_cmd(cmd: list[str], cwd: Path | None = None, env: dict[str, str] | None = None) -> None:
    print("+", " ".join(cmd))
    subprocess.run(cmd, cwd=str(cwd or ROOT), env=env, check=True)


def render_diagrams(need_svg: bool, need_pdf: bool) -> list[str]:
    mmd_files = sorted(DIAGRAMS_DIR.glob("*.mmd"))
    if not mmd_files:
        return []

    mmdc = require_tool(
        "mmdc",
        [TOOLS_MMDC / "mmdc.cmd", TOOLS_MMDC / "mmdc"],
    )

    DIAGRAMS_RENDERED.mkdir(parents=True, exist_ok=True)
    SRC_DIAGRAMS_ASSETS.mkdir(parents=True, exist_ok=True)

    puppeteer_cfg = os.getenv("MMDC_PUPPETEER_CONFIG")
    extra_args = ["-p", puppeteer_cfg] if puppeteer_cfg else []

    rendered_names: list[str] = []
    for mmd in mmd_files:
        base = mmd.stem
        rendered_names.append(base)
        if need_svg:
            svg_out = DIAGRAMS_RENDERED / f"{base}.svg"
            run_cmd([mmdc, *extra_args, "-i", str(mmd), "-o", str(svg_out)])
            shutil.copy2(svg_out, SRC_DIAGRAMS_ASSETS / f"{base}.svg")
        if need_pdf:
            pdf_out = DIAGRAMS_RENDERED / f"{base}.pdf"
            run_cmd([mmdc, *extra_args, "-i", str(mmd), "-o", str(pdf_out)])
            shutil.copy2(pdf_out, SRC_DIAGRAMS_ASSETS / f"{base}.pdf")
    return rendered_names


def active_chapters() -> list[Path]:
    content = verify_book.strip_html_comments(SUMMARY_PATH.read_text(encoding="utf-8"))
    rel_links = verify_book.SUMMARY_LINK_RE.findall(content)
    return [EBOOK_SRC / rel for rel in rel_links]


def active_summary_entries() -> list[tuple[str, Path]]:
    content = verify_book.strip_html_comments(SUMMARY_PATH.read_text(encoding="utf-8"))
    return [(title, EBOOK_SRC / rel) for title, rel in SUMMARY_ENTRY_RE.findall(content)]


def render_agent_markdown(md_path: Path) -> str:
    """Return clean Markdown with inlined code includes, Mermaid source, and absolute asset URLs."""
    text = expand_includes(md_path)

    def _inline_mermaid(match: re.Match[str]) -> str:
        alt, name = match.group(1).strip(), match.group(2)
        mmd_path = DIAGRAMS_DIR / f"{name}.mmd"
        if mmd_path.is_file():
            source = mmd_path.read_text(encoding="utf-8").strip()
            label = alt or name
            return f"**Diagram: {label}** (`diagrams/{name}.mmd`)\n\n```mermaid\n{source}\n```"
        return f"![{alt}]({SITE_BASE_URL}/assets/diagrams/{name}.svg)"

    text = DIAGRAM_IMG_RE.sub(_inline_mermaid, text)
    text = RELATIVE_ASSET_IMG_RE.sub(rf"![\1]({SITE_BASE_URL}/\2)", text)
    return text.strip() + "\n"


def git_lastmod_iso(path: Path) -> str:
    """Return latest Git commit date (YYYY-MM-DD) for path, falling back to UTC today."""
    try:
        res = subprocess.run(
            ["git", "log", "-1", "--format=%cs", "--", str(path)],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            check=False,
        )
        date_str = res.stdout.strip()
        if res.returncode == 0 and re.fullmatch(r"\d{4}-\d{2}-\d{2}", date_str):
            return date_str
    except OSError:
        pass
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def build_agent_discovery_files(out_dir: Path) -> None:
    """Generate llms.txt, llms-full.txt, mirrored .md chapters, robots.txt, and sitemap.xml."""
    entries = active_summary_entries()
    rendered_chapters: list[str] = []
    chapter_links: list[str] = []
    sitemap_urls: list[tuple[str, str, str]] = [
        (f"{SITE_BASE_URL}/", git_lastmod_iso(SUMMARY_PATH), "1.0")
    ]

    for title, chapter_path in entries:
        md_content = render_agent_markdown(chapter_path)
        (out_dir / chapter_path.name).write_text(md_content, encoding="utf-8")
        rendered_chapters.append(md_content.rstrip("\n"))

        md_url = f"{SITE_BASE_URL}/{chapter_path.name}"
        html_name = f"{chapter_path.stem}.html"
        html_url = (
            f"{SITE_BASE_URL}/"
            if chapter_path.name == "00-front-matter.md"
            else f"{SITE_BASE_URL}/{html_name}"
        )
        chapter_links.append(f"- [{title}]({md_url}) ([HTML]({html_url}))")

        alt_link = f'<link rel="alternate" type="text/markdown" href="{xml_escape(md_url)}" title="Page Markdown Source">'
        html_targets = [out_dir / html_name]
        if chapter_path.name == "00-front-matter.md":
            html_targets.append(out_dir / "index.html")
            (out_dir / "index.md").write_text(md_content, encoding="utf-8")
        for target_html in html_targets:
            if target_html.is_file():
                page_text = target_html.read_text(encoding="utf-8")
                if 'title="Page Markdown Source"' not in page_text and "</head>" in page_text:
                    target_html.write_text(
                        page_text.replace("</head>", f"        {alt_link}\n    </head>", 1),
                        encoding="utf-8",
                    )

        if chapter_path.name != "00-front-matter.md":
            sitemap_urls.append((html_url, git_lastmod_iso(chapter_path), "0.8"))

    today_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    sitemap_urls.append((f"{SITE_BASE_URL}/llms.txt", today_utc, "0.7"))
    sitemap_urls.append((f"{SITE_BASE_URL}/llms-full.txt", today_utc, "0.7"))

    llms_full_header = "\n".join(
        [
            "# From Blueprints to Agents — Full Book Markdown",
            "",
            "*The SDLC You Know, and the One That's Here*",
            "",
            f"- **Author:** Peter Ho (`@peterho-codes`) — adapted from `open-swe-book` (`1.0b16`, commit `a16935d`, © 2026 Thomas Hastings)",
            f"- **Version:** `{BOOK_VERSION}`",
            f"- **Read online (HTML):** {SITE_BASE_URL}/",
            f"- **Source repository:** {REPO_BASE_URL}",
            "- **Licences:** CC BY-SA 4.0 (prose, figures, Mermaid diagrams, adapted templates; DRM-free) · MIT Licence (companion code in `examples/waitlist-app/`)",
        ]
    )
    llms_full = llms_full_header + "\n\n---\n\n" + "\n\n---\n\n".join(rendered_chapters) + "\n"
    (out_dir / "llms-full.txt").write_text(llms_full, encoding="utf-8")

    llms_lines = [
        "# From Blueprints to Agents",
        "",
        "> A concise, practitioner-first open textbook (~67,000 words, UK English, CC BY-SA 4.0) bridging classic SDLC artefacts (DFDs, C4, ADRs, UML, Python design patterns, AppSec, CI/CD) to agentic software engineering, paired with an MIT-licensed FastAPI companion codebase (`examples/waitlist-app/`).",
        "",
        f"- **Author:** Peter Ho (`@peterho-codes`) — adapted from `open-swe-book` (`1.0b16`, commit `a16935d`, © 2026 Thomas Hastings)",
        f"- **Version:** `{BOOK_VERSION}`",
        f"- **Online HTML:** {SITE_BASE_URL}/",
        f"- **Full Book (single-fetch Markdown):** [{SITE_BASE_URL}/llms-full.txt]({SITE_BASE_URL}/llms-full.txt)",
        f"- **Source Repository:** {REPO_BASE_URL}",
        f"- **Licences:** CC BY-SA 4.0 (prose, figures, diagrams; DRM-free) · MIT Licence (`examples/waitlist-app/`)",
        "",
        "## Chapters (Clean Markdown with Inlined Code & Mermaid Source)",
        "",
        *chapter_links,
        "",
        "## Companion Repository & University Instructor Pack",
        "",
        f"- [Repository README]({REPO_BASE_URL}/blob/main/README.md)",
        f"- [Companion FastAPI App (`examples/waitlist-app/`)]({REPO_BASE_URL}/tree/main/examples/waitlist-app) — runs locally offline; tagged milestones `ch03`–`ch09`",
        f"- [Companion Agent Rules (`examples/waitlist-app/AGENTS.md`)]({REPO_BASE_URL}/blob/main/examples/waitlist-app/AGENTS.md)",
        f"- [Instructor Pack Guide]({REPO_BASE_URL}/blob/main/docs/instructor-pack/README.md)",
        f"- [MQA COPPA 2.0 Table 4 Course Information (Malaysia, 4 cr / 160h)]({REPO_BASE_URL}/blob/main/docs/instructor-pack/mqa-table4-course-information.md)",
        f"- [UK Module Specification (FHEQ L6 / QAA / BCS, 15 CATS / 150h)]({REPO_BASE_URL}/blob/main/docs/instructor-pack/uk-module-specification.md)",
        f"- [ABET CAC & EAC Course Syllabus + CQI Plan]({REPO_BASE_URL}/blob/main/docs/instructor-pack/abet-course-syllabus.md)",
        f"- [Assessment Briefs, Rubric, AI Policy & 15-Question Viva Bank]({REPO_BASE_URL}/blob/main/docs/instructor-pack/assessment-briefs-and-viva-bank.md)",
        f"- [Latest DRM-Free Release (EPUB, PDF & Cover)]({REPO_BASE_URL}/releases/latest)",
        "",
        "## Optional",
        "",
        f"- [Sitemap (`sitemap.xml`)]({SITE_BASE_URL}/sitemap.xml)",
        f"- [Robots Policy (`robots.txt`)]({SITE_BASE_URL}/robots.txt)",
        f"- [Citation Metadata (`CITATION.cff`)]({REPO_BASE_URL}/blob/main/CITATION.cff)",
        "",
    ]
    (out_dir / "llms.txt").write_text("\n".join(llms_lines), encoding="utf-8")

    robots_lines = [
        "User-agent: *",
        "Allow: /",
        "",
        "User-agent: OAI-SearchBot",
        "Allow: /",
        "",
        "User-agent: GPTBot",
        "Allow: /",
        "",
        "User-agent: ClaudeBot",
        "Allow: /",
        "",
        "User-agent: PerplexityBot",
        "Allow: /",
        "",
        "User-agent: Google-Extended",
        "Allow: /",
        "",
        f"Sitemap: {SITE_BASE_URL}/sitemap.xml",
        "",
    ]
    (out_dir / "robots.txt").write_text("\n".join(robots_lines), encoding="utf-8")

    sitemap_lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    for loc, lastmod, priority in sitemap_urls:
        sitemap_lines.extend(
            [
                "  <url>",
                f"    <loc>{xml_escape(loc)}</loc>",
                f"    <lastmod>{xml_escape(lastmod)}</lastmod>",
                f"    <priority>{xml_escape(priority)}</priority>",
                "  </url>",
            ]
        )
    sitemap_lines.append("</urlset>")
    sitemap_lines.append("")
    (out_dir / "sitemap.xml").write_text("\n".join(sitemap_lines), encoding="utf-8")
    print(
        f"Generated agent discovery files: llms.txt, llms-full.txt, robots.txt, "
        f"sitemap.xml, and {len(entries)} mirrored .md chapter(s)."
    )


def expand_includes(md_path: Path) -> str:
    text = md_path.read_text(encoding="utf-8")

    def _replace(match: re.Match[str]) -> str:
        rel_path, anchor = match.group(1), match.group(2)
        target = (md_path.parent / rel_path).resolve()
        if not anchor:
            return target.read_text(encoding="utf-8").rstrip("\n")
        found_start, found_end, lines = verify_book.extract_anchor_lines(target, anchor)
        if not (found_start and found_end):
            raise RuntimeError(
                f"Anchor '{anchor}' missing or unclosed in {rel_path} (from {md_path})"
            )
        return "\n".join(lines).rstrip("\n")

    return verify_book.INCLUDE_RE.sub(_replace, text)


def write_pandoc_sources(
    chapters: list[Path],
    out_dir: Path,
    pdf_diagrams: bool,
    strip_inline_cover: bool = False,
) -> list[Path]:
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    outputs: list[Path] = []
    for chapter in chapters:
        expanded = expand_includes(chapter)
        if pdf_diagrams:
            expanded = SVG_ASSET_RE.sub(r"assets/diagrams/\1.pdf", expanded)
        if strip_inline_cover:
            expanded = INLINE_COVER_RE.sub("", expanded)
        # In Pandoc output, footnote definitions are hoisted to page footnotes
        # (PDF) or endnotes (EPUB), leaving footnote-only "### Sources" headings empty.
        expanded = EMPTY_SOURCES_RE.sub("\n\n", expanded)
        dest = out_dir / chapter.name
        dest.write_text(expanded, encoding="utf-8")
        outputs.append(dest)
    return outputs


def build_html(out_dir: Path) -> None:
    mdbook = require_tool("mdbook", [TOOLS_BIN / "mdbook.exe", TOOLS_BIN / "mdbook"])
    run_cmd([mdbook, "build", "--dest-dir", str(out_dir), str(EBOOK_DIR)])


def build_epub(
    chapters: list[Path],
    cover_path: Path | None,
    fonts: list[Path],
    out_dir: Path,
) -> Path:
    pandoc = require_tool("pandoc", [TOOLS_BIN / "pandoc.exe", TOOLS_BIN / "pandoc"])
    sources = write_pandoc_sources(
        chapters,
        out_dir / "_pandoc_epub",
        pdf_diagrams=False,
        strip_inline_cover=cover_path is not None,
    )
    out_file = out_dir / "from-blueprints-to-agents.epub"
    out_file.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        pandoc,
        "--file-scope",
        *[str(s) for s in sources],
        f"--resource-path={EBOOK_SRC}",
        f"--lua-filter={CALLOUTS_LUA}",
        f"--css={EPUB_CSS}",
        "--highlight-style=kate",
        "--metadata",
        "title=From Blueprints to Agents",
        "--metadata",
        "subtitle=The SDLC You Know, and the One That's Here",
        "--metadata",
        "author=Peter Ho (@peterho-codes) — adapted from open-swe-book",
        "--metadata",
        "rights=CC BY-SA 4.0 (DRM-free)",
        "--metadata",
        "lang=en-GB",
        "--toc",
        "--toc-depth=2",
    ]
    for ttf in fonts:
        cmd.append(f"--epub-embed-font={ttf}")
    if cover_path is not None:
        cmd.append(f"--epub-cover-image={cover_path}")
    cmd.extend(["-o", str(out_file)])
    run_cmd(cmd)
    return out_file


def build_pdf(chapters: list[Path], cover_path: Path | None, out_dir: Path) -> Path:
    pandoc = require_tool("pandoc", [TOOLS_BIN / "pandoc.exe", TOOLS_BIN / "pandoc"])
    engine = resolve_tool(
        "tectonic", [TOOLS_BIN / "tectonic.exe", TOOLS_BIN / "tectonic"]
    ) or resolve_tool("xelatex", [TOOLS_BIN / "xelatex.exe", TOOLS_BIN / "xelatex"])
    if engine is None:
        raise RuntimeError(
            "Neither 'tectonic' nor 'xelatex' found. "
            "Run scripts/setup_local_tools.ps1 or install texlive-xetex."
        )

    use_full_bleed = cover_path is not None and COVER_SRC.is_file()
    sources = write_pandoc_sources(
        chapters,
        out_dir / "_pandoc_pdf",
        pdf_diagrams=True,
        strip_inline_cover=use_full_bleed,
    )
    out_file = out_dir / "from-blueprints-to-agents.pdf"
    out_file.parent.mkdir(parents=True, exist_ok=True)
    # Stage fonts inside out_dir/_fonts/ so fontspec receives a drive-less
    # relative path (avoids Tectonic 0.17 Windows os error 123 on 'C:/.../OT').
    local_fonts_dir = out_dir / "_fonts"
    if local_fonts_dir.exists():
        shutil.rmtree(local_fonts_dir)
    if FONTS_SRC.is_dir():
        shutil.copytree(FONTS_SRC, local_fonts_dir)
    preamble_tmp = out_dir / "_preamble.tex"
    preamble_tmp.write_text(
        LATEX_PREAMBLE.read_text(encoding="utf-8").replace("ebook/fonts/", "_fonts/"),
        encoding="utf-8",
    )
    local_cover = out_dir / "_cover.png"
    if use_full_bleed:
        shutil.copy2(COVER_SRC, local_cover)
    common_pandoc_args = [
        pandoc,
        "--file-scope",
        *[str(s) for s in sources],
        f"--resource-path={EBOOK_SRC}",
        f"--lua-filter={CALLOUTS_LUA}",
        f"--include-in-header={preamble_tmp}",
        "--top-level-division=chapter",
        "--highlight-style=kate",
        "-V",
        "documentclass=report",
        "-V",
        "classoption=oneside",
        "-V",
        "fontsize=10.5pt",
        "--metadata",
        "title=From Blueprints to Agents",
        "--metadata",
        "subtitle=The SDLC You Know, and the One That's Here",
        "--metadata",
        "author=Peter Ho (@peterho-codes) — adapted from open-swe-book",
        "--metadata",
        "lang=en-GB",
        "--toc",
        "--toc-depth=2",
    ]
    tex_file = out_dir / "from-blueprints-to-agents.tex"
    run_cmd([*common_pandoc_args, "--standalone", "-o", str(tex_file)])
    if use_full_bleed:
        # Replace Pandoc's plain \maketitle with a true Page 1 full-bleed cover (zero blank page).
        tex_text = tex_file.read_text(encoding="utf-8")
        cover_page = (
            "\\begin{titlepage}\n"
            "\\newgeometry{margin=0pt}\n"
            "\\pagecolor{coverbg}\n"
            "\\thispagestyle{empty}\n"
            "\\topskip=0pt\n"
            "\\offinterlineskip\n"
            "\\vbox to 0.998\\paperheight{%\n"
            "\\vfill\n"
            "\\hbox to \\paperwidth{\\hss\\includegraphics[width=\\paperwidth,height=0.998\\paperheight,keepaspectratio]{_cover.png}\\hss}%\n"
            "\\vfill\n"
            "}\n"
            "\\end{titlepage}\n"
            "\\nopagecolor\n"
            "\\restoregeometry\n"
        )
        tex_text, replaced = re.subn(
            r"\\begin\{document\}\s*\\maketitle\b",
            lambda _: "\\begin{document}\n" + cover_page,
            tex_text,
            count=1,
        )
        if replaced != 1:
            raise RuntimeError(
                "Failed to replace \\begin{document} \\maketitle with full-bleed cover."
            )
        tex_file.write_text(tex_text, encoding="utf-8")

    if Path(engine).name.lower().startswith("tectonic"):
        cache_dir = ROOT / ".tools" / "tectonic-cache"
        cache_dir.mkdir(parents=True, exist_ok=True)
        env = os.environ.copy()
        env["TECTONIC_CACHE_DIR"] = str(cache_dir)
        run_cmd([engine, "--outdir", str(out_dir), str(tex_file)], cwd=out_dir, env=env)
    else:
        # Run XeLaTeX twice so table of contents and cross-references settle.
        run_cmd([engine, "-interaction=nonstopmode", str(tex_file)], cwd=out_dir)
        run_cmd([engine, "-interaction=nonstopmode", str(tex_file)], cwd=out_dir)
    if tex_file.is_file():
        tex_file.unlink()
    for tmp_tex in (preamble_tmp, local_cover):
        if tmp_tex.is_file():
            tmp_tex.unlink()
    if local_fonts_dir.exists():
        shutil.rmtree(local_fonts_dir)
    return out_file


def parse_formats(raw: str) -> set[str]:
    allowed = {"html", "epub", "pdf"}
    selected = {part.strip().lower() for part in raw.split(",") if part.strip()}
    unknown = selected - allowed
    if unknown:
        raise SystemExit(f"Unsupported format(s): {sorted(unknown)}. Expected {sorted(allowed)}.")
    if not selected:
        raise SystemExit("At least one format must be selected.")
    return selected


def main() -> int:
    parser = argparse.ArgumentParser(description="Build ebook formats locally or in CI.")
    parser.add_argument(
        "--formats",
        default="html,epub,pdf",
        help="Comma-separated formats to build: html, epub, pdf (default: html,epub,pdf)",
    )
    parser.add_argument(
        "--out-dir",
        default=str(EBOOK_BUILD),
        help="Output directory for built editions (default: ebook/book)",
    )
    args = parser.parse_args()
    formats = parse_formats(args.formats)
    out_dir = Path(args.out_dir).resolve()

    print("Step 1/3: Verifying book links, includes, and diagram mirrors...")
    if verify_book.main() != 0:
        return 1

    print("Step 2/3: Rendering Mermaid diagrams...")
    need_svg = bool(formats & {"html", "epub"})
    need_pdf = "pdf" in formats
    rendered = render_diagrams(need_svg=need_svg, need_pdf=need_pdf)
    print(f"Rendered {len(rendered)} Mermaid diagram(s): {', '.join(rendered)}")

    print("Step 3/3: Building requested edition(s)...")
    cover_path = stage_cover_asset()
    if cover_path is not None:
        print(f"Staged cover asset: {cover_path}")
    fonts = stage_font_assets()
    if fonts:
        print(f"Staged {len(fonts)} font file(s) from {FONTS_SRC}")
    images = stage_image_assets()
    if images:
        print(f"Staged {len(images)} image asset(s) from {IMAGES_SRC}")
    chapters = active_chapters()
    if "html" in formats:
        build_html(out_dir)
        build_agent_discovery_files(out_dir)
    if "epub" in formats:
        epub_path = build_epub(chapters, cover_path, fonts, out_dir)
        print(f"Built EPUB: {epub_path} ({epub_path.stat().st_size} bytes)")
    if "pdf" in formats:
        pdf_path = build_pdf(chapters, cover_path, out_dir)
        print(f"Built PDF:  {pdf_path} ({pdf_path.stat().st_size} bytes)")

    for tmp_dir in (out_dir / "_pandoc_epub", out_dir / "_pandoc_pdf"):
        if tmp_dir.exists():
            shutil.rmtree(tmp_dir)

    print("All requested formats built successfully.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

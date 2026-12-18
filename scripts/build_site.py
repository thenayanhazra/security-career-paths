#!/usr/bin/env python3
"""Build the static documentation site and structured JSON data for security-career-paths.

Zero third-party dependencies (Python 3.12 standard library only).
Reads directly from canonical Markdown files so the site and JSON datasets never drift.
"""

from __future__ import annotations

import argparse
import html
import json
import re
import shutil
import sys
from pathlib import Path
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import validate as validator  # noqa: E402

REPO_URL = "https://github.com/thenayanhazra/security-career-paths"
SITE_BASE_URL = "https://thenayanhazra.github.io/security-career-paths/"
SITE_ROOT_PATH = "/security-career-paths/"
JOB_CRAWLER_BASE_URL = "https://thenayanhazra.github.io/ai-job-crawler/"
PATH_JOB_QUERIES: dict[str, str] = {
    "ai-governance-assurance": "AI Governance",
    "ai-red-teaming": "AI Red Team",
    "ai-security-engineering": "AI Security",
    "application-security": "AppSec",
    "cloud-security": "Cloud Security",
    "detection-engineering": "Detection Engineer",
    "governance-risk-compliance": "GRC",
    "hardware-iot-security": "Hardware Security",
    "identity-access-management": "IAM",
    "incident-response-forensics": "Incident Response",
    "offensive-security": "Penetration Tester",
    "ot-industrial-security": "OT Security",
    "privacy": "Privacy",
    "security-awareness-culture": "Security Awareness",
    "security-engineering-architecture": "Security Architect",
    "security-leadership": "CISO",
    "security-operations": "SOC Analyst",
    "threat-intelligence": "Threat Intelligence",
    "vulnerability-management": "Vulnerability Management",
    "vulnerability-research": "Vulnerability Research",
}


def job_crawler_url_for(slug: str, fallback_title: str = "") -> str:
    """Return the deep-linked ai-job-crawler URL pre-filtered for a career path."""
    query = PATH_JOB_QUERIES.get(slug) or fallback_title or slug.replace("-", " ")
    return f"{JOB_CRAWLER_BASE_URL}?{urlencode({'q': query})}"


FAMILY_ORDER = [
    "Defend",
    "Attack and assess",
    "Build",
    "Govern",
    "AI security",
    "Leadership",
]
FAMILY_CLASSES = {
    "Defend": "fam-defend",
    "Attack and assess": "fam-attack",
    "Build": "fam-build",
    "Govern": "fam-govern",
    "AI security": "fam-ai",
    "Leadership": "fam-leadership",
}
WORK_STYLE_KEYS = [
    ("making things work", "building", "Building, automating & designing systems"),
    ("finding the flaw", "breaking", "Breaking systems & finding flaws"),
    ("spotting the signal", "defending", "Spotting signals & responding under pressure"),
    ("bringing order", "organising", "Bringing order to messy large-scale problems"),
    ("weighing trade-offs", "governing", "Weighing trade-offs, writing & advising"),
    ("teaching", "teaching", "Teaching, communicating & designing useful learning"),
]
CODING_LEVEL_MAP = [
    ("daily", ("daily", "Daily, seriously")),
    ("regularly", ("regularly", "Regularly, for automation")),
    ("occasionally", ("occasionally", "Occasionally, scripts & queries")),
    ("rarely", ("rarely", "Rarely")),
]


def latest_reviewed_label(records: list[dict]) -> str:
    """Return the latest 'Month YYYY' review date across parsed path/guide records."""
    best: tuple[int, int, str] = (0, 0, "")
    for rec in records:
        raw = rec.get("last_reviewed", "")
        m = re.match(r"([A-Za-z]+)\s+(\d{4})\b", raw)
        if not m:
            continue
        month_name = m.group(1)
        month_num = validator.MONTH_INDEX.get(month_name.lower())
        year_num = int(m.group(2))
        if month_num and (year_num, month_num) > (best[0], best[1]):
            best = (year_num, month_num, f"{month_name.capitalize()} {year_num}")
    return best[2] or "December 2026"


def strip_md_inline(text: str) -> str:
    """Strip inline Markdown formatting to plain text."""
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    s = re.sub(r"[*_`]", "", s)
    return re.sub(r"\s+", " ", s).strip()


def rewrite_link_target(target: str, source_rel: Path) -> str:
    """Rewrite relative Markdown links to built HTML links."""
    if re.match(r"^(https?://|mailto:|#)", target):
        return target
    path_part, sep, anchor = target.partition("#")
    if not path_part:
        return target
    resolved = (ROOT / source_rel.parent / path_part).resolve()
    try:
        rel_from_root = resolved.relative_to(ROOT)
    except ValueError:
        return target

    if rel_from_root.name in {"LICENSE", "CONTRIBUTING.md", "CODE_OF_CONDUCT.md", "CHANGELOG.md"}:
        return f"{REPO_URL}/blob/main/{rel_from_root.name}"

    if rel_from_root == Path("README.md"):
        dest_rel = Path("index.html")
    elif rel_from_root.suffix == ".md":
        dest_rel = rel_from_root.with_suffix(".html")
    else:
        dest_rel = rel_from_root

    # Compute relative path from source_rel's built HTML location
    src_html_dir = source_rel.parent
    depth = 0 if src_html_dir == Path(".") else len(src_html_dir.parts)
    prefix = "../" * depth
    out = f"{prefix}{dest_rel.as_posix()}"
    if sep and anchor:
        out = f"{out}#{anchor}"
    return out


def render_inline(text: str, source_rel: Path) -> str:
    """Render inline Markdown (code, links, bold, italic) safely to HTML."""
    # Protect inline code first
    code_tokens: list[str] = []

    def _code_repl(m: re.Match[str]) -> str:
        code_tokens.append(f"<code>{html.escape(m.group(1))}</code>")
        return f"\x00CODE{len(code_tokens) - 1}\x00"

    s = re.sub(r"`([^`]+)`", _code_repl, text)

    # Protect links next
    link_tokens: list[str] = []

    def _link_repl(m: re.Match[str]) -> str:
        label = render_inline_formatting_only(m.group(1))
        raw_href = m.group(2).strip()
        href = rewrite_link_target(raw_href, source_rel)
        external = bool(re.match(r"^https?://", href))
        extra = ' target="_blank" rel="noopener noreferrer"' if external else ""
        link_tokens.append(f'<a href="{html.escape(href, quote=True)}"{extra}>{label}</a>')
        return f"\x00LINK{len(link_tokens) - 1}\x00"

    s = re.sub(r"(?<!!)\[([^\]]+)\]\(([^)]+)\)", _link_repl, s)
    s = render_inline_formatting_only(s)

    for idx, tok in enumerate(link_tokens):
        s = s.replace(f"\x00LINK{idx}\x00", tok)
    for idx, tok in enumerate(code_tokens):
        s = s.replace(f"\x00CODE{idx}\x00", tok)
    return s


def render_inline_formatting_only(text: str) -> str:
    """Escape HTML and apply bold/italic emphasis."""
    s = html.escape(text)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", s)
    return s


def render_markdown(
    md_text: str,
    source_rel: Path,
    *,
    strip_footer: bool = False,
    strip_h1: bool = False,
    enhance_neighbours: bool = False,
    glossary_anchors: bool = False,
) -> tuple[str, list[tuple[str, str]]]:
    """Convert Markdown text into clean semantic HTML plus a list of (id, title) h2 TOC items."""
    lines = md_text.splitlines()
    if strip_footer:
        # Remove trailing navigation footer (`---` followed by `[← ...]` line)
        for i in range(len(lines) - 1, max(-1, len(lines) - 6), -1):
            if lines[i].strip() == "---":
                tail = "\n".join(lines[i + 1 :]).strip()
                if tail.startswith("[←"):
                    lines = lines[:i]
                    break

    out: list[str] = []
    toc: list[tuple[str, str]] = []
    slug_counts: dict[str, int] = {}
    i = 0
    n = len(lines)
    current_h2 = ""

    def next_slug(heading_text: str) -> str:
        base = validator.github_slug(heading_text)
        seen = slug_counts.get(base, 0)
        slug_counts[base] = seen + 1
        return base if seen == 0 else f"{base}-{seen}"

    while i < n:
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        # Fenced code block
        if stripped.startswith("```"):
            lang = stripped[3:].strip()
            buf: list[str] = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                buf.append(lines[i])
                i += 1
            i += 1  # consume closing fence
            if lang != "mermaid":
                code_html = html.escape("\n".join(buf))
                out.append(f'<pre><code>{code_html}</code></pre>')
            continue

        # Horizontal rule
        if stripped == "---":
            out.append("<hr>")
            i += 1
            continue

        # Heading
        h_match = re.match(r"^(#{1,4})\s+(.*)$", line)
        if h_match:
            level = len(h_match.group(1))
            raw_title = h_match.group(2).strip()
            slug = next_slug(raw_title)
            if level == 1 and strip_h1:
                i += 1
                continue
            if level == 2:
                current_h2 = raw_title
                toc.append((slug, strip_md_inline(raw_title)))
            out.append(f'<h{level} id="{slug}">{render_inline(raw_title, source_rel)}</h{level}>')
            i += 1
            continue

        # Blockquote
        if stripped.startswith(">"):
            q_lines: list[str] = []
            while i < n and lines[i].strip().startswith(">"):
                q_lines.append(re.sub(r"^>\s?", "", lines[i].strip()))
                i += 1
            out.append(f'<blockquote><p>{render_inline(" ".join(q_lines), source_rel)}</p></blockquote>')
            continue

        # Pipe table
        if stripped.startswith("|") and i + 1 < n and re.match(r"^\|[\s:|-]+\|?$", lines[i + 1].strip()):
            header_cells = [c.strip() for c in stripped.strip("|").split("|")]
            i += 2  # skip header + separator
            body_rows: list[list[str]] = []
            while i < n and lines[i].strip().startswith("|"):
                row_cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                body_rows.append(row_cells)
                i += 1
            thead = "".join(f"<th>{render_inline(c, source_rel)}</th>" for c in header_cells)
            row_htmls: list[str] = []
            for row in body_rows:
                tr_attr = ""
                if glossary_anchors and row:
                    term_slug = validator.github_slug(strip_md_inline(row[0]))
                    if term_slug:
                        tr_attr = f' id="term-{term_slug}"'
                tds = "".join(f"<td>{render_inline(c, source_rel)}</td>" for c in row)
                row_htmls.append(f"<tr{tr_attr}>{tds}</tr>")
            tbody = "".join(row_htmls)
            out.append(
                f'<div class="table-wrap"><table><thead><tr>{thead}</tr></thead><tbody>{tbody}</tbody></table></div>'
            )
            continue

        # Unordered list
        if re.match(r"^-\s+", stripped):
            items: list[str] = []
            while i < n and re.match(r"^-\s+", lines[i].strip()):
                items.append(re.sub(r"^-\s+", "", lines[i].strip()))
                i += 1
            lis = "".join(f"<li>{render_inline(it, source_rel)}</li>" for it in items)
            out.append(f"<ul>{lis}</ul>")
            continue

        # Ordered list
        if re.match(r"^\d+\.\s+", stripped):
            items = []
            while i < n and re.match(r"^\d+\.\s+", lines[i].strip()):
                items.append(re.sub(r"^\d+\.\s+", "", lines[i].strip()))
                i += 1
            lis = "".join(f"<li>{render_inline(it, source_rel)}</li>" for it in items)
            out.append(f"<ol>{lis}</ol>")
            continue

        # Paragraph (accumulate consecutive plain lines)
        p_lines: list[str] = []
        while (
            i < n
            and lines[i].strip()
            and not lines[i].strip().startswith(("#", ">", "|", "```", "---"))
            and not re.match(r"^(?:-\s+|\d+\.\s+)", lines[i].strip())
        ):
            p_lines.append(lines[i].strip())
            i += 1
        para = " ".join(p_lines)

        if para.startswith("*Last reviewed:") and para.endswith("*"):
            out.append(f'<p class="last-reviewed">{html.escape(para.strip("*"))}</p>')
        elif enhance_neighbours and current_h2 == "Neighbouring paths":
            links = re.findall(r"\[([^\]]+)\]\(([^)]+)\)", para)
            chips = "".join(
                f'<a class="chip-link" href="{html.escape(rewrite_link_target(href, source_rel), quote=True)}">'
                f"{html.escape(label)}</a>"
                for label, href in links
            )
            out.append(f'<div class="neighbour-chips">{chips}</div>')
        else:
            out.append(f"<p>{render_inline(para, source_rel)}</p>")

    return "\n".join(out), toc


def parse_readme_paths(readme_text: str) -> list[dict[str, str]]:
    """Extract ordered path entries from README.md's main table."""
    entries: list[dict[str, str]] = []
    for line in readme_text.splitlines():
        if not line.strip().startswith("|") or "paths/" not in line:
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 4:
            continue
        m = re.search(r"\[([^\]]+)\]\(paths/([a-z0-9-]+)\.md\)", cells[1])
        if not m:
            continue
        entries.append(
            {
                "family": cells[0],
                "slug": m.group(2),
                "readme_title": m.group(1),
                "one_line": cells[2],
                "typical_entry": cells[3],
            }
        )
    return entries


def parse_choosing_facets(
    choose_text: str,
) -> tuple[dict[str, list[str]], list[tuple[str, str]], dict[str, tuple[str, str]]]:
    """Parse work styles, style options and coding levels per path slug from guides/choosing-a-path.md."""
    tables = validator.extract_markdown_tables(choose_text)
    work_styles: dict[str, list[str]] = {}
    work_style_options: list[tuple[str, str]] = []
    seen_style_keys: set[str] = set()
    coding: dict[str, tuple[str, str]] = {}

    if len(tables) >= 1:
        for line in tables[0].splitlines()[2:]:
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) < 2:
                continue
            raw_label = strip_md_inline(cells[0])
            row_label = raw_label.lower()
            matched = next(((k, lbl) for prefix, k, lbl in WORK_STYLE_KEYS if prefix in row_label), None)
            if matched:
                style_key, display_label = matched
            else:
                # Automatically include any future row added to choosing-a-path.md
                style_key = validator.github_slug(raw_label)[:24] or "other"
                display_label = raw_label
            if style_key not in seen_style_keys:
                seen_style_keys.add(style_key)
                work_style_options.append((style_key, display_label))
            for slug in re.findall(r"\.\./paths/([a-z0-9-]+)\.md", cells[1]):
                work_styles.setdefault(slug, [])
                if style_key not in work_styles[slug]:
                    work_styles[slug].append(style_key)

    if len(tables) >= 2:
        for line in tables[1].splitlines()[2:]:
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) < 2:
                continue
            row_label = cells[0].lower()
            code_pair = next((v for prefix, v in CODING_LEVEL_MAP if row_label.startswith(prefix)), None)
            if not code_pair:
                continue
            for slug in re.findall(r"\.\./paths/([a-z0-9-]+)\.md", cells[1]):
                coding[slug] = code_pair

    return work_styles, work_style_options, coding


NON_CERT_PLACEHOLDERS = (
    "no standard certification",
    "an mba or equivalent",
)


def parse_certifications_data(certs_text: str, path_meta: dict[str, dict]) -> dict:
    """Build structured JSON entries from guides/certifications.md without turning prose notes into certs."""
    entries: list[dict[str, str]] = []
    sections = dict(validator.split_sections(certs_text))
    by_path = sections.get("By path", "")

    for line in by_path.splitlines():
        if not line.strip().startswith("|") or "../paths/" not in line:
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 4:
            continue
        m = re.search(r"\.\./paths/([a-z0-9-]+)\.md", cells[0])
        if not m:
            continue
        slug = m.group(1)
        pinfo = path_meta.get(slug, {})
        for level_name, raw_cell in zip(("Starting", "Building", "Advanced"), cells[1:4]):
            cleaned = strip_md_inline(raw_cell)
            if not cleaned or cleaned in ("—", "-"):
                continue
            if cleaned.lower().startswith("no standard certification"):
                continue

            # Separate trailing prose commentary after a full stop (e.g. ". The field is new; ...")
            head, sep, tail_note = cleaned.partition(". ")
            cell_note = tail_note.strip() if sep else ""

            parts = [part.strip() for part in head.split(";") if part.strip()]
            cert_items: list[str] = []
            extra_notes: list[str] = []
            for part in parts:
                if any(part.lower().startswith(ph) for ph in NON_CERT_PLACEHOLDERS):
                    note_text = part.rstrip(".") + "."
                    extra_notes.append(note_text[0].upper() + note_text[1:])
                else:
                    cert_items.append(part)

            combined_note = " ".join(n for n in [cell_note, *extra_notes] if n).strip()
            for idx, item in enumerate(cert_items):
                rec: dict[str, str] = {
                    "name": item,
                    "level": level_name,
                    "path_slug": slug,
                    "path_title": pinfo.get("title", slug),
                    "family": pinfo.get("family", ""),
                    "path_url": f"paths/{slug}.html",
                }
                if combined_note and idx == len(cert_items) - 1:
                    rec["note"] = combined_note
                entries.append(rec)

    return {"entries": entries}


def parse_transitions_data(moving_text: str) -> dict:
    """Parse career transition rows from guides/moving-between-paths.md."""
    moves: list[dict] = []
    sections = dict(validator.split_sections(moving_text))
    common = sections.get("Common moves", "")
    for line in common.splitlines():
        if not line.strip().startswith("|") or line.strip().startswith("| From") or line.strip().startswith("|---"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 4:
            continue
        from_slugs = re.findall(r"\.\./paths/([a-z0-9-]+)\.md", cells[0])
        to_slugs = re.findall(r"\.\./paths/([a-z0-9-]+)\.md", cells[1])
        moves.append(
            {
                "from_label": strip_md_inline(cells[0]),
                "from_slugs": from_slugs,
                "to_label": strip_md_inline(cells[1]),
                "to_slugs": to_slugs,
                "carries_over": strip_md_inline(cells[2]),
                "to_add": strip_md_inline(cells[3]),
            }
        )
    return {"moves": moves}


def parse_glossary_terms(glossary_text: str) -> list[dict[str, str]]:
    """Extract glossary terms and anchor slugs for inclusion in the client-side search index."""
    terms: list[dict[str, str]] = []
    for line in glossary_text.splitlines():
        if not line.strip().startswith("|") or line.strip().startswith("| Term") or line.strip().startswith("|---"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 2:
            continue
        term = strip_md_inline(cells[0])
        defn = strip_md_inline(cells[1])
        if term and defn:
            terms.append({"term": term, "slug": validator.github_slug(term), "definition": defn})
    return terms


def parse_interviews_data(interview_text: str) -> dict:
    """Parse structured Q&As, stages and failure points from guides/interview-preparation.md."""
    # Render inline links relative to root-level interviews.html; resolve guide-relative paths first.
    guide_rel = Path("guides/interview-preparation.md")
    root_rel = Path("interviews.md")

    def _render_root_inline(md_fragment: str) -> str:
        # Rewrite local Markdown links authored relative to guides/interview-preparation.md into root-relative targets
        def _fix_md_link(m: re.Match[str]) -> str:
            label, href = m.group(1), m.group(2).strip()
            if re.match(r"^(https?://|mailto:|#)", href):
                return m.group(0)
            path_part, sep, anchor = href.partition("#")
            resolved = (ROOT / guide_rel.parent / path_part).resolve()
            try:
                rel_from_root = resolved.relative_to(ROOT).as_posix()
            except ValueError:
                return m.group(0)
            return f"[{label}]({rel_from_root}{sep}{anchor})"

        normalised = re.sub(r"(?<!!)\[([^\]]+)\]\(([^)]+)\)", _fix_md_link, md_fragment)
        return render_inline(normalised, root_rel)

    sections = dict(validator.split_sections(interview_text))

    # 1. Interview stages table
    stages: list[dict[str, str]] = []
    stages_body = sections.get("How security interviews actually work", "")
    for line in stages_body.splitlines():
        if not line.strip().startswith("|") or line.strip().startswith("| Stage") or line.strip().startswith("|---"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 4:
            stages.append(
                {
                    "stage": strip_md_inline(cells[0]),
                    "length": strip_md_inline(cells[1]),
                    "tests": strip_md_inline(cells[2]),
                    "how_to_pass": strip_md_inline(cells[3]),
                }
            )

    # 2. Questions & model answers (supporting structured bullet steps under Strong answer)
    qa_body = sections.get("Typical interview questions and strong answers", "")
    questions: list[dict] = []
    categories_order: list[str] = []
    current_cat = ""
    current_q: dict | None = None
    in_answer_block = False

    def _flush() -> None:
        nonlocal current_q, in_answer_block
        if current_q:
            lead = current_q.pop("_answer_lead", "")
            bullets = current_q.pop("_answer_bullets", [])
            parts_plain = [strip_md_inline(lead)] if lead else []
            parts_plain.extend(strip_md_inline(b) for b in bullets)
            current_q["answer"] = " ".join(p for p in parts_plain if p).strip()
            html_chunks: list[str] = []
            if lead:
                html_chunks.append(f"<p>{_render_root_inline(lead)}</p>")
            if bullets:
                li_html = "".join(f"<li>{_render_root_inline(b)}</li>" for b in bullets)
                html_chunks.append(f"<ul class=\"qa-answer-steps\">{li_html}</ul>")
            current_q["answer_html"] = "".join(html_chunks)
            questions.append(current_q)
            current_q = None
            in_answer_block = False

    for raw_line in qa_body.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        m_h3 = re.match(r"^###\s+(.+)$", line)
        if m_h3:
            _flush()
            current_cat = strip_md_inline(m_h3.group(1))
            if current_cat not in categories_order:
                categories_order.append(current_cat)
            continue
        m_h4 = re.match(r"^####\s+(.+)$", line)
        if m_h4:
            _flush()
            q_text = strip_md_inline(m_h4.group(1))
            q_slug = validator.github_slug(m_h4.group(1))
            current_q = {
                "id": q_slug,
                "category": current_cat,
                "category_slug": validator.github_slug(current_cat),
                "level": "",
                "question": q_text,
                "testing": "",
                "answer": "",
                "answer_html": "",
                "failures": "",
                "failures_html": "",
                "guide_url": f"guides/interview-preparation.html#{q_slug}",
                "_answer_lead": "",
                "_answer_bullets": [],
            }
            continue
        if current_q is not None:
            if line.startswith("**Level:**"):
                in_answer_block = False
                current_q["level"] = strip_md_inline(line.split("**Level:**", 1)[1].strip())
            elif line.startswith("**What they are testing:**"):
                in_answer_block = False
                val = line.split("**What they are testing:**", 1)[1].strip()
                current_q["testing"] = strip_md_inline(val)
            elif line.startswith("**Strong answer:**"):
                in_answer_block = True
                current_q["_answer_lead"] = line.split("**Strong answer:**", 1)[1].strip()
            elif line.startswith("**Common failure points:**"):
                in_answer_block = False
                val = line.split("**Common failure points:**", 1)[1].strip()
                current_q["failures"] = strip_md_inline(val)
                current_q["failures_html"] = _render_root_inline(val)
            elif in_answer_block and line.startswith("- "):
                current_q["_answer_bullets"].append(line[2:].strip())

    _flush()

    # 3. Points of failure groups
    failure_groups: list[dict] = []
    pf_body = sections.get("Points of failure: why strong candidates get rejected", "")
    cur_fg: dict | None = None
    for raw_line in pf_body.splitlines():
        line = raw_line.strip()
        m_h3 = re.match(r"^###\s+(.+)$", line)
        if m_h3:
            cur_fg = {"title": strip_md_inline(m_h3.group(1)), "items": []}
            failure_groups.append(cur_fg)
        elif cur_fg is not None and line.startswith("- "):
            cur_fg["items"].append(strip_md_inline(line[2:].strip()))

    cat_counts: dict[str, int] = {}
    for q in questions:
        cat_counts[q["category"]] = cat_counts.get(q["category"], 0) + 1
    categories = [
        {"name": name, "slug": validator.github_slug(name), "count": cat_counts.get(name, 0)}
        for name in categories_order
    ]

    return {
        "stages": stages,
        "categories": categories,
        "questions": questions,
        "failure_groups": failure_groups,
    }


def extract_root_bullet_items(section_md: str, source_rel: Path) -> list[dict]:
    """Extract Markdown '- ' bullets as plain text, root-relative HTML, and structured links."""
    root_rel = Path("study-plan.md")

    def _to_root_md(md_fragment: str) -> str:
        def _fix_md_link(m: re.Match[str]) -> str:
            label, href = m.group(1), m.group(2).strip()
            if re.match(r"^(https?://|mailto:|#)", href):
                return m.group(0)
            path_part, sep, anchor = href.partition("#")
            resolved = (ROOT / source_rel.parent / path_part).resolve()
            try:
                rel_from_root = resolved.relative_to(ROOT).as_posix()
            except ValueError:
                return m.group(0)
            return f"[{label}]({rel_from_root}{sep}{anchor})"

        return re.sub(r"(?<!!)\[([^\]]+)\]\(([^)]+)\)", _fix_md_link, md_fragment)

    items: list[dict] = []
    for raw_line in section_md.splitlines():
        stripped = raw_line.strip()
        if not stripped.startswith("- "):
            continue
        body_md = stripped[2:].strip()
        norm_md = _to_root_md(body_md)
        links: list[dict[str, str]] = []
        for label, href in re.findall(r"(?<!!)\[([^\]]+)\]\(([^)]+)\)", norm_md):
            target = rewrite_link_target(href.strip(), root_rel)
            links.append({"label": strip_md_inline(label), "url": target})
        items.append(
            {
                "text": strip_md_inline(body_md),
                "html": render_inline(norm_md, root_rel),
                "links": links,
            }
        )
    return items


def render_shell(
    *,
    title: str,
    description: str,
    site_root: str,
    active_nav: str,
    body_html: str,
    canonical_path: str = "",
    include_tools_js: bool = False,
    has_sidebar: bool = False,
) -> str:
    """Wrap page content in the shared HTML5 editorial shell."""
    nav_items = [
        ("home", "Overview", f"{site_root}index.html"),
        ("finder", "Path Finder", f"{site_root}finder.html"),
        ("study-plan", "Study Plan", f"{site_root}study-plan.html"),
        ("certifications", "Certifications", f"{site_root}certifications.html"),
        ("map", "Transition Map", f"{site_root}map.html"),
        ("interviews", "Interview Prep", f"{site_root}interviews.html"),
        ("glossary", "Glossary", f"{site_root}guides/glossary.html"),
    ]
    nav_html = "".join(
        f'<a href="{href}"{" aria-current=\"page\"" if key == active_nav else ""}>{label}</a>'
        for key, label, href in nav_items
    )
    menu_btn_html = (
        '<button id="menu-toggle" class="icon-btn menu-btn" type="button" '
        'aria-label="Toggle navigation menu" aria-expanded="false">☰</button>'
    )
    mobile_drawer_html = ""
    if not has_sidebar:
        drawer_links = "".join(
            f'<li><a href="{href}"{" aria-current=\"page\"" if key == active_nav else ""}>{label}</a></li>'
            for key, label, href in nav_items
        )
        mobile_drawer_html = (
            '<nav id="mobile-nav-drawer" class="mobile-nav-drawer" aria-label="Mobile navigation">'
            '<div class="sidebar-group"><h2 class="sidebar-heading">Explore</h2>'
            f'<ul class="sidebar-list">{drawer_links}</ul></div>'
            '<div class="sidebar-group"><h2 class="sidebar-heading">Start here</h2>'
            '<ul class="sidebar-list">'
            f'<li><a href="{site_root}guides/choosing-a-path.html">How to choose a path</a></li>'
            f'<li><a href="{site_root}guides/foundations.html">Foundations</a></li>'
            f'<li><a href="{site_root}guides/first-role.html">Getting your first role</a></li>'
            f'<li><a href="{site_root}guides/interview-preparation.html">Interview preparation</a></li>'
            f'<li><a href="{site_root}guides/practice.html">Practice labs and platforms</a></li>'
            "</ul></div></nav>"
        )

    canonical_url = SITE_BASE_URL + canonical_path.lstrip("/")
    canonical_tags = (
        f'  <link rel="canonical" href="{html.escape(canonical_url, quote=True)}">\n'
        f'  <meta property="og:url" content="{html.escape(canonical_url, quote=True)}">\n'
        if canonical_path is not None
        else ""
    )
    tools_script = (
        f'<script src="{site_root}assets/tools.js" defer></script>' if include_tools_js else ""
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="site-root" content="{site_root}">
  <meta name="description" content="{html.escape(description, quote=True)}">
{canonical_tags}  <meta property="og:title" content="{html.escape(title, quote=True)} — Security Career Paths">
  <meta property="og:description" content="{html.escape(description, quote=True)}">
  <meta property="og:type" content="website">
  <meta property="og:image" content="{SITE_BASE_URL}assets/og-card.jpg">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{html.escape(title, quote=True)} — Security Career Paths">
  <meta name="twitter:description" content="{html.escape(description, quote=True)}">
  <meta name="twitter:image" content="{SITE_BASE_URL}assets/og-card.jpg">
  <title>{html.escape(title)} — Security Career Paths</title>
  <link rel="icon" type="image/svg+xml" href="{site_root}assets/favicon.svg">
  <script>(function(){{try{{var t=localStorage.getItem("scp-theme")||(window.matchMedia&&window.matchMedia("(prefers-color-scheme: dark)").matches?"dark":"light");document.documentElement.setAttribute("data-theme",t);}}catch(e){{}}}})();</script>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&family=Newsreader:ital,opsz,wght@0,6..72,500;0,6..72,600;1,6..72,400&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="{site_root}assets/styles.css">
</head>
<body>
  <a class="skip-link" href="#main-content">Skip to content</a>

  <header class="site-header">
    <div class="header-inner">
      <div class="header-left">
        {menu_btn_html}
        <a class="brand" href="{site_root}index.html">
          <span class="brand-mark" aria-hidden="true">SC</span>
          <span>Security Career Paths</span>
        </a>
      </div>

      <nav class="top-nav" aria-label="Primary navigation">
        {nav_html}
      </nav>

      <div class="header-actions">
        <button class="search-trigger" type="button" data-open-search aria-label="Search paths, guides and certifications">
          <span aria-hidden="true">⌕</span>
          <span class="search-label">Search…</span>
          <span class="kbd">/</span>
        </button>
        <button id="theme-toggle" class="icon-btn" type="button" aria-label="Toggle dark theme">☾</button>
        <a class="icon-btn" href="{REPO_URL}" target="_blank" rel="noopener noreferrer" aria-label="View repository on GitHub" title="View on GitHub">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
            <path d="M12 .5C5.65.5.5 5.65.5 12c0 5.09 3.29 9.4 7.86 10.92.58.11.79-.25.79-.56 0-.28-.01-1.02-.02-2-3.2.7-3.88-1.54-3.88-1.54-.52-1.33-1.28-1.69-1.28-1.69-1.05-.72.08-.7.08-.7 1.16.08 1.77 1.19 1.77 1.19 1.03 1.77 2.7 1.26 3.36.96.1-.75.4-1.26.73-1.55-2.55-.29-5.24-1.28-5.24-5.68 0-1.26.45-2.29 1.19-3.09-.12-.29-.52-1.46.11-3.05 0 0 .97-.31 3.18 1.18a11.05 11.05 0 0 1 5.79 0c2.21-1.49 3.18-1.18 3.18-1.18.63 1.59.23 2.76.11 3.05.74.8 1.19 1.83 1.19 3.09 0 4.41-2.69 5.39-5.26 5.67.41.36.78 1.06.78 2.14 0 1.55-.01 2.8-.01 3.18 0 .31.21.68.8.56A11.51 11.51 0 0 0 23.5 12C23.5 5.65 18.35.5 12 .5Z"/>
          </svg>
        </a>
      </div>
    </div>
  </header>
  {mobile_drawer_html}

  <main id="main-content">
    {body_html}
  </main>

  <footer class="site-footer">
    <div class="footer-inner">
      <div>Security Career Paths · CC BY 4.0 · Mapped to NICE v2.2.0 &amp; ENISA ECSF</div>
      <div class="footer-links">
        <a href="{site_root}finder.html">Path Finder</a>
        <a href="{site_root}study-plan.html">90-Day Study Plan</a>
        <a href="{site_root}certifications.html">Certifications</a>
        <a href="{site_root}map.html">Transition Map</a>
        <a href="{site_root}interviews.html">Interview Prep</a>
        <a href="{site_root}data/paths.json">JSON Data</a>
        <a href="{REPO_URL}" target="_blank" rel="noopener noreferrer">GitHub</a>
        <a href="{REPO_URL}/blob/main/CONTRIBUTING.md" target="_blank" rel="noopener noreferrer">Contribute</a>
      </div>
    </div>
  </footer>

  <div id="search-backdrop" class="search-backdrop" aria-hidden="true">
    <div class="search-dialog" role="dialog" aria-modal="true" aria-label="Search site">
      <div class="search-input-row">
        <span aria-hidden="true" style="color:var(--ink-muted);">⌕</span>
        <input id="search-input" type="search" placeholder="Search paths, certifications, acronyms, guides…" autocomplete="off">
        <span class="kbd">ESC</span>
      </div>
      <div id="search-results" class="search-results"></div>
    </div>
  </div>

  <script src="{site_root}assets/app.js" defer></script>
  {tools_script}
</body>
</html>
"""


def build_sidebar_html(
    paths: list[dict],
    guides: list[dict],
    site_root: str,
    current_rel: str,
) -> str:
    """Render the sticky left navigation sidebar grouped by Explore, Guides and 6 Path Families."""
    blocks: list[str] = []

    blocks.append(
        '<div class="sidebar-group"><h2 class="sidebar-heading">Explore</h2>'
        '<ul class="sidebar-list">'
        f'<li><a href="{site_root}index.html">Overview</a></li>'
        f'<li><a href="{site_root}finder.html">Path Finder</a></li>'
        f'<li><a href="{site_root}study-plan.html">90-Day Study Plan</a></li>'
        f'<li><a href="{site_root}certifications.html">Certifications Explorer</a></li>'
        f'<li><a href="{site_root}map.html">Career Transition Map</a></li>'
        f'<li><a href="{site_root}interviews.html">Interview Prep</a></li>'
        "</ul></div>"
    )

    guide_links = "".join(
        f'<li><a href="{site_root}{g["url"]}"'
        f'{" aria-current=\"page\"" if g["url"] == current_rel else ""}>'
        f'{html.escape(g["title"])}</a></li>'
        for g in guides
    )
    blocks.append(
        f'<div class="sidebar-group"><h2 class="sidebar-heading">Guides</h2>'
        f'<ul class="sidebar-list">{guide_links}</ul></div>'
    )

    for family in FAMILY_ORDER:
        fam_paths = [p for p in paths if p["family"] == family]
        if not fam_paths:
            continue
        links = "".join(
            f'<li><a href="{site_root}{p["url"]}"'
            f'{" aria-current=\"page\"" if p["url"] == current_rel else ""}>'
            f'{html.escape(p["title"])}</a></li>'
            for p in fam_paths
        )
        blocks.append(
            f'<div class="sidebar-group"><h2 class="sidebar-heading">{html.escape(family)}</h2>'
            f'<ul class="sidebar-list">{links}</ul></div>'
        )

    return f'<aside id="docs-sidebar" class="sidebar" aria-label="Documentation navigation">{"".join(blocks)}</aside>'


def render_toc_html(toc: list[tuple[str, str]]) -> str:
    if not toc:
        return ""
    items = "".join(
        f'<li><a href="#{html.escape(slug, quote=True)}">{html.escape(label)}</a></li>'
        for slug, label in toc
    )
    return (
        '<aside class="toc" aria-label="On this page">'
        '<h2 class="toc-title">On this page</h2>'
        f"<ul>{items}</ul>"
        "</aside>"
    )


def build_site(out_dir: Path) -> None:
    """Build all HTML pages, assets, and JSON datasets into out_dir."""
    if out_dir.exists():
        shutil.rmtree(out_dir)
    (out_dir / "paths").mkdir(parents=True)
    (out_dir / "guides").mkdir(parents=True)
    (out_dir / "data").mkdir(parents=True)
    shutil.copytree(ROOT / "site" / "assets", out_dir / "assets")
    (out_dir / ".nojekyll").write_text("", encoding="utf-8")

    readme_text = (ROOT / "README.md").read_text(encoding="utf-8")
    choose_text = (ROOT / "guides" / "choosing-a-path.md").read_text(encoding="utf-8")
    certs_text = (ROOT / "guides" / "certifications.md").read_text(encoding="utf-8")
    moving_text = (ROOT / "guides" / "moving-between-paths.md").read_text(encoding="utf-8")
    glossary_text = (ROOT / "guides" / "glossary.md").read_text(encoding="utf-8")
    interviews_text = (ROOT / "guides" / "interview-preparation.md").read_text(encoding="utf-8")

    readme_paths = parse_readme_paths(readme_text)
    work_styles, work_style_options, coding_map = parse_choosing_facets(choose_text)

    # 1. Parse all paths into structured metadata
    paths_data: list[dict] = []
    paths_by_slug: dict[str, dict] = {}
    study_inputs_by_slug: dict[str, dict] = {}
    search_index: list[dict] = []

    for rp in readme_paths:
        slug = rp["slug"]
        rel_md = Path("paths") / f"{slug}.md"
        md_path = ROOT / rel_md
        text = md_path.read_text(encoding="utf-8")
        h1_m = re.match(r"^#\s+(.+)$", text, flags=re.M)
        title = h1_m.group(1).strip() if h1_m else rp["readme_title"]
        rev_m = re.search(r"^\*Last reviewed:\s*([^*]+)\*", text, flags=re.M)
        last_reviewed = rev_m.group(1).strip() if rev_m else ""
        quote_m = re.search(r"^>\s+(.+)$", text, flags=re.M)
        summary = quote_m.group(1).strip() if quote_m else rp["one_line"]

        sections = dict(validator.split_sections(text))
        fw_m = re.search(r"\*\*Framework names:\*\*\s*(.+)$", sections.get("Roles along the way", ""), flags=re.M)
        frameworks = strip_md_inline(fw_m.group(1)) if fw_m else ""

        neigh_body = sections.get("Neighbouring paths", "").split("\n---", 1)[0]
        neighbours = [
            link[:-3]
            for link in validator.extract_links(neigh_body)
            if link.endswith(".md") and "/" not in link
        ]

        trade_offs = [
            strip_md_inline(re.sub(r"^-\s+", "", line.strip()))
            for line in sections.get("Trade-offs", "").splitlines()
            if line.strip().startswith("- ")
        ]
        ready_to_apply = [
            strip_md_inline(re.sub(r"^-\s+", "", line.strip()))
            for line in sections.get("Ready to apply", "").splitlines()
            if line.strip().startswith("- ")
        ]

        skills_items = extract_root_bullet_items(sections.get("Skills that matter", ""), rel_md)
        learn_items = extract_root_bullet_items(sections.get("Learn for free", ""), rel_md)
        practise_items = extract_root_bullet_items(sections.get("Practise", ""), rel_md)

        coding_key, coding_label = coding_map.get(slug, ("occasionally", "Occasionally"))
        entry_lower = rp["typical_entry"].lower()
        entry_accessible = any(
            token in entry_lower
            for token in (
                "beginner-friendly",
                "possible to enter directly",
                "varies",
                "career changer",
                "learning design",
            )
        )

        job_query = PATH_JOB_QUERIES.get(slug, title)
        job_url = job_crawler_url_for(slug, title)
        fam_slug = validator.github_slug(rp["family"])

        record = {
            "slug": slug,
            "title": title,
            "family": rp["family"],
            "one_line": rp["one_line"],
            "summary": summary,
            "typical_entry": rp["typical_entry"],
            "entry_accessible": entry_accessible,
            "coding_level": coding_key,
            "coding_label": coding_label,
            "work_styles": work_styles.get(slug, []),
            "last_reviewed": last_reviewed,
            "frameworks": frameworks,
            "neighbours": neighbours,
            "trade_offs": trade_offs,
            "ready_to_apply": ready_to_apply,
            "job_search_query": job_query,
            "job_search_url": job_url,
            "url": f"paths/{slug}.html",
        }
        paths_data.append(record)
        paths_by_slug[slug] = record
        study_inputs_by_slug[slug] = {
            "slug": slug,
            "title": title,
            "family": rp["family"],
            "family_slug": fam_slug,
            "one_line": rp["one_line"],
            "typical_entry": rp["typical_entry"],
            "coding_label": coding_label,
            "url": f"paths/{slug}.html",
            "interview_url": f"interviews.html?category={fam_slug}",
            "job_search_query": job_query,
            "job_search_url": job_url,
            "skills": skills_items,
            "learn_resources": learn_items,
            "practice_tasks": practise_items,
            "ready_milestones": ready_to_apply,
        }

        search_index.append(
            {
                "title": title,
                "kind": f"Path · {rp['family']}",
                "url": f"paths/{slug}.html",
                "summary": summary,
                "meta": f"{rp['family']} {frameworks} {rp['typical_entry']}",
                "body": strip_md_inline(text),
            }
        )

    # 2. Parse guides in curated display order
    guide_order = [
        ("choosing-a-path", "Four questions and common misconceptions to pick a direction."),
        ("foundations", "Networking, Linux, Windows, scripting, cloud and home-lab basics."),
        ("first-role", "Side-door roles, CVs, communities and landing your first security job."),
        ("interview-preparation", "Interview stages, prep checklist, 40 Q&As with model answers and common points of failure."),
        ("interviews-and-portfolios", "Portfolio rubrics, project README structure and high-signal project ideas by family."),
        ("employers-and-markets", "MSSPs, consultancies, in-house teams, vendors and regional hiring."),
        ("moving-between-paths", "Common lateral moves, what carries over and what to add."),
        ("senior-progression", "Advancing past mid-level into Staff+ IC or leadership tracks."),
        ("certifications", "Certifications by path and level, prerequisites and 2026 changes."),
        ("practice", "Free and freemium labs, datasets and non-lab portfolio exercises."),
        ("working-with-ai", "Using AI effectively on the job and while learning without hollowing out fundamentals."),
        ("staying-current", "A sustainable reading habit, newsletters, podcasts and reports."),
        ("glossary", "Plain-English definitions for ~60 common acronyms and terms."),
    ]
    guides_data: list[dict] = []
    for slug, blurb in guide_order:
        md_path = ROOT / "guides" / f"{slug}.md"
        text = md_path.read_text(encoding="utf-8")
        h1_m = re.match(r"^#\s+(.+)$", text, flags=re.M)
        title = h1_m.group(1).strip() if h1_m else slug
        rev_m = re.search(r"^\*Last reviewed:\s*([^*]+)\*", text, flags=re.M)
        last_reviewed = rev_m.group(1).strip() if rev_m else ""
        rec = {
            "slug": slug,
            "title": title,
            "blurb": blurb,
            "last_reviewed": last_reviewed,
            "url": f"guides/{slug}.html",
        }
        guides_data.append(rec)
        search_index.append(
            {
                "title": title,
                "kind": "Guide",
                "url": f"guides/{slug}.html",
                "summary": blurb,
                "meta": f"guide {slug}",
                "body": strip_md_inline(text),
            }
        )

    # Add Glossary terms to search index with direct row anchors for instant acronym lookups
    for term_entry in parse_glossary_terms(glossary_text):
        anchor = f"#term-{term_entry['slug']}" if term_entry.get("slug") else ""
        search_index.append(
            {
                "title": term_entry["term"],
                "kind": "Glossary",
                "url": f"guides/glossary.html{anchor}",
                "summary": term_entry["definition"],
                "meta": f"glossary acronym {term_entry['term']}",
                "body": term_entry["definition"],
            }
        )

    certs_data = parse_certifications_data(certs_text, paths_by_slug)
    transitions_data = parse_transitions_data(moving_text)
    interviews_data = parse_interviews_data(interviews_text)

    # Build structured 90-day study plans dataset from extracted path sections + certifications
    certs_by_path: dict[str, dict[str, list[str]]] = {}
    for entry in certs_data.get("entries", []):
        pslug = entry.get("path_slug", "")
        lvl = entry.get("level", "").lower()
        if pslug and lvl in {"starting", "building", "advanced"}:
            certs_by_path.setdefault(pslug, {"starting": [], "building": [], "advanced": []})
            certs_by_path[pslug][lvl].append(entry["name"])

    study_plans_data: dict[str, list[dict]] = {"plans": []}
    for p in paths_data:
        pslug = p["slug"]
        plan_rec = dict(study_inputs_by_slug[pslug])
        plan_rec["certifications"] = certs_by_path.get(
            pslug, {"starting": [], "building": [], "advanced": []}
        )
        study_plans_data["plans"].append(plan_rec)

    # Add individual Interview Prep Q&As to search index with direct anchors
    for q in interviews_data["questions"]:
        search_index.append(
            {
                "title": q["question"],
                "kind": f"Interview Q&A · {q['category']}",
                "url": q["guide_url"],
                "summary": q["testing"],
                "meta": f"interview question {q['category']} failure",
                "body": f"{q['testing']} {q['answer']} {q['failures']}",
            }
        )

    # Write machine-readable JSON datasets
    (out_dir / "data" / "paths.json").write_text(
        json.dumps(paths_data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    (out_dir / "data" / "guides.json").write_text(
        json.dumps(guides_data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    (out_dir / "data" / "certifications.json").write_text(
        json.dumps(certs_data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    (out_dir / "data" / "transitions.json").write_text(
        json.dumps(transitions_data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    (out_dir / "data" / "interviews.json").write_text(
        json.dumps(interviews_data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    (out_dir / "data" / "study-plans.json").write_text(
        json.dumps(study_plans_data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    (out_dir / "data" / "search-index.json").write_text(
        json.dumps(search_index, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    # 3. Render individual Path pages
    for idx, p in enumerate(paths_data):
        rel_md = Path("paths") / f'{p["slug"]}.md'
        md_text = (ROOT / rel_md).read_text(encoding="utf-8")
        content_html, toc = render_markdown(
            md_text, rel_md, strip_footer=True, enhance_neighbours=True
        )
        sidebar = build_sidebar_html(paths_data, guides_data, "../", p["url"])
        toc_html = render_toc_html(toc)
        fam_cls = FAMILY_CLASSES.get(p["family"], "fam-leadership")

        prev_p = paths_data[idx - 1] if idx > 0 else None
        next_p = paths_data[idx + 1] if idx + 1 < len(paths_data) else None
        pager_parts: list[str] = []
        if prev_p:
            pager_parts.append(
                f'<a class="pager-link" href="../{prev_p["url"]}">'
                f'<span class="pager-dir">← Previous path</span>'
                f'<span class="pager-title">{html.escape(prev_p["title"])}</span></a>'
            )
        else:
            pager_parts.append("<span></span>")
        if next_p:
            pager_parts.append(
                f'<a class="pager-link" style="text-align:right;" href="../{next_p["url"]}">'
                f'<span class="pager-dir">Next path →</span>'
                f'<span class="pager-title">{html.escape(next_p["title"])}</span></a>'
            )

        fam_slug = validator.github_slug(p["family"])
        interview_cta = (
            '<div class="path-interview-cta">'
            "<div>"
            f'<div class="qa-block-label">Next steps · {html.escape(p["family"])}</div>'
            f'<p>Test yourself on {html.escape(p["family"])} interview scenarios, build a 90-day study schedule, or browse live open roles matching this path.</p>'
            "</div>"
            '<div class="path-interview-cta-actions">'
            f'<a class="btn btn-primary" href="../interviews.html?category={html.escape(fam_slug, quote=True)}">Practise {html.escape(p["family"])} Q&amp;As →</a>'
            f'<a class="btn btn-secondary" href="{html.escape(p["job_search_url"], quote=True)}" target="_blank" rel="noopener noreferrer">See live open roles →</a>'
            f'<a class="btn btn-secondary" href="../study-plan.html?path={html.escape(p["slug"], quote=True)}">90-Day Study Plan</a>'
            '<a class="btn btn-secondary" href="../guides/interview-preparation.html">Prep plan &amp; failure points</a>'
            "</div>"
            "</div>"
        )

        body = f"""
        <div class="docs-layout">
          {sidebar}
          <article class="article-wrap prose">
            <nav class="breadcrumbs" aria-label="Breadcrumb">
              <a href="../index.html">Overview</a>
              <span aria-hidden="true">/</span>
              <a href="../index.html#the-paths">Paths</a>
              <span aria-hidden="true">/</span>
              <span>{html.escape(p["family"])}</span>
            </nav>
            <div class="article-meta-bar">
              <span class="badge {fam_cls}">{html.escape(p["family"])}</span>
              <span class="meta-pill">Entry: {html.escape(p["typical_entry"])}</span>
              <span class="meta-pill">Coding: {html.escape(p["coding_label"])}</span>
            </div>
            {content_html}
            {interview_cta}
            <div class="article-pager">{"".join(pager_parts)}</div>
          </article>
          {toc_html}
        </div>
        """
        page_html = render_shell(
            title=p["title"],
            description=p["summary"],
            site_root="../",
            active_nav="",
            body_html=body,
            canonical_path=p["url"],
            has_sidebar=True,
        )
        (out_dir / "paths" / f'{p["slug"]}.html').write_text(page_html, encoding="utf-8")

    # 4. Render individual Guide pages
    for idx, g in enumerate(guides_data):
        rel_md = Path("guides") / f'{g["slug"]}.md'
        md_text = (ROOT / rel_md).read_text(encoding="utf-8")
        content_html, toc = render_markdown(
            md_text,
            rel_md,
            strip_footer=True,
            glossary_anchors=(g["slug"] == "glossary"),
        )
        sidebar = build_sidebar_html(paths_data, guides_data, "../", g["url"])
        toc_html = render_toc_html(toc)

        # Add a helpful link to the interactive counterpart on key guides
        tool_banner = ""
        if g["slug"] == "choosing-a-path":
            tool_banner = (
                '<p style="margin:0 0 18px;"><a class="btn btn-secondary" href="../finder.html">'
                "Try the interactive Path Finder →</a></p>"
            )
        elif g["slug"] == "certifications":
            tool_banner = (
                '<p style="margin:0 0 18px;"><a class="btn btn-secondary" href="../certifications.html">'
                "Open the filterable Certifications Explorer →</a></p>"
            )
        elif g["slug"] == "moving-between-paths":
            tool_banner = (
                '<p style="margin:0 0 18px;"><a class="btn btn-secondary" href="../map.html">'
                "Explore the interactive Career Transition Map →</a></p>"
            )
        elif g["slug"] == "interview-preparation":
            tool_banner = (
                '<p style="margin:0 0 18px;"><a class="btn btn-secondary" href="../interviews.html">'
                "Open the interactive Interview Prep Question Bank →</a></p>"
            )

        prev_g = guides_data[idx - 1] if idx > 0 else None
        next_g = guides_data[idx + 1] if idx + 1 < len(guides_data) else None
        pager_parts = []
        if prev_g:
            pager_parts.append(
                f'<a class="pager-link" href="../{prev_g["url"]}">'
                f'<span class="pager-dir">← Previous guide</span>'
                f'<span class="pager-title">{html.escape(prev_g["title"])}</span></a>'
            )
        else:
            pager_parts.append("<span></span>")
        if next_g:
            pager_parts.append(
                f'<a class="pager-link" style="text-align:right;" href="../{next_g["url"]}">'
                f'<span class="pager-dir">Next guide →</span>'
                f'<span class="pager-title">{html.escape(next_g["title"])}</span></a>'
            )

        body = f"""
        <div class="docs-layout">
          {sidebar}
          <article class="article-wrap prose">
            <nav class="breadcrumbs" aria-label="Breadcrumb">
              <a href="../index.html">Overview</a>
              <span aria-hidden="true">/</span>
              <span>Guides</span>
            </nav>
            {tool_banner}
            {content_html}
            <div class="article-pager">{"".join(pager_parts)}</div>
          </article>
          {toc_html}
        </div>
        """
        guide_nav = (
            "glossary"
            if g["slug"] == "glossary"
            else ("interviews" if g["slug"] == "interview-preparation" else "")
        )
        page_html = render_shell(
            title=g["title"],
            description=g["blurb"],
            site_root="../",
            active_nav=guide_nav,
            body_html=body,
            canonical_path=g["url"],
            has_sidebar=True,
        )
        (out_dir / "guides" / f'{g["slug"]}.html').write_text(page_html, encoding="utf-8")

    # 5. Render Home page (index.html)
    family_sections_html: list[str] = []
    for fam in FAMILY_ORDER:
        fam_paths = [p for p in paths_data if p["family"] == fam]
        fam_cls = FAMILY_CLASSES.get(fam, "fam-leadership")
        cards = "".join(
            f'<a class="path-card" href="{p["url"]}">'
            f'<div><div class="path-card-title">{html.escape(p["title"])}</div>'
            f'<p class="path-card-desc">{html.escape(p["one_line"])}</p></div>'
            f'<div class="path-card-meta">Entry: {html.escape(p["typical_entry"])}</div>'
            f"</a>"
            for p in fam_paths
        )
        family_sections_html.append(
            f'<div class="family-section">'
            f'<div class="family-heading"><span class="badge {fam_cls}">{html.escape(fam)}</span>'
            f'<h3>{len(fam_paths)} {"path" if len(fam_paths) == 1 else "paths"}</h3></div>'
            f'<div class="paths-grid">{cards}</div></div>'
        )

    guides_cards_html = "".join(
        f'<a class="guide-card" href="{g["url"]}">'
        f'<div class="guide-card-title">{html.escape(g["title"])}</div>'
        f'<p class="guide-card-sub">{html.escape(g["blurb"])}</p></a>'
        for g in guides_data
    )

    latest_updated = latest_reviewed_label([*paths_data, *guides_data])

    home_body = f"""
    <div class="page-shell">
      <section class="hero">
        <p class="hero-eyebrow">Open reference · Updated {html.escape(latest_updated)}</p>
        <h1>A clear map of careers in security and AI security.</h1>
        <p class="hero-lead">
          Security is not one job. A detection engineer, a penetration tester, a privacy specialist and an AI red-teamer share a field and little else. Compare all {len(paths_data)} paths side by side—what the work involves, honest trade-offs, how people get in, and where to learn, mostly for free.
        </p>
        <div class="hero-actions">
          <a class="btn btn-primary" href="finder.html">Find your path →</a>
          <a class="btn btn-secondary" href="#the-paths">Browse all {len(paths_data)} paths</a>
          <a class="btn btn-secondary" href="interviews.html">Interview Prep</a>
        </div>
        <div class="stats-strip">
          <div class="stat-item"><span class="stat-num">{len(paths_data)}</span><span class="stat-label">Career paths across 6 families</span></div>
          <div class="stat-item"><span class="stat-num">{len(guides_data)}</span><span class="stat-label">Cross-cutting career guides</span></div>
          <div class="stat-item"><span class="stat-num">{len(certs_data["entries"])}</span><span class="stat-label">Mapped certifications</span></div>
          <div class="stat-item"><span class="stat-num">{len(interviews_data["questions"])}</span><span class="stat-label">Interview Q&amp;As with answers</span></div>
        </div>
      </section>

      <section class="section-block">
        <div class="section-header">
          <div>
            <h2>Interactive tools</h2>
            <p>Narrow your choices, filter certifications, trace sideways moves and drill interview questions.</p>
          </div>
        </div>
        <div class="tools-grid">
          <a class="tool-card" href="finder.html">
            <div>
              <div class="tool-kicker">Decision aid</div>
              <h3>Interactive Path Finder</h3>
              <p>Answer five quick questions about how you like to work, coding appetite, hours and background to rank matching paths.</p>
            </div>
            <span class="tool-cta">Open Path Finder →</span>
          </a>
          <a class="tool-card" href="study-plan.html">
            <div>
              <div class="tool-kicker">12-week roadmap</div>
              <h3>90-Day Study Plan</h3>
              <p>Pick any of the {len(paths_data)} paths, your starting level and weekly hours to generate a tracked 12-week study and lab checklist.</p>
            </div>
            <span class="tool-cta">Build your study plan →</span>
          </a>
          <a class="tool-card" href="certifications.html">
            <div>
              <div class="tool-kicker">Filterable matrix</div>
              <h3>Certifications Explorer</h3>
              <p>Search and filter certifications across all {len(paths_data)} paths by family, level (Starting, Building, Advanced) or issuer.</p>
            </div>
            <span class="tool-cta">Explore certifications →</span>
          </a>
          <a class="tool-card" href="map.html">
            <div>
              <div class="tool-kicker">Career graph</div>
              <h3>Career Transition Map</h3>
              <p>Click any path to highlight neighbouring roles and see what carries over and what to add when switching directions.</p>
            </div>
            <span class="tool-cta">Open Transition Map →</span>
          </a>
          <a class="tool-card" href="interviews.html">
            <div>
              <div class="tool-kicker">Practice bank</div>
              <h3>Interview Prep</h3>
              <p>Filter {len(interviews_data["questions"])} real-world interview questions by domain, test yourself before revealing model answers, and review failure points.</p>
            </div>
            <span class="tool-cta">Drill interview Q&amp;As →</span>
          </a>
        </div>
      </section>

      <section id="the-paths" class="section-block">
        <div class="section-header">
          <div>
            <h2>The {len(paths_data)} paths</h2>
            <p>Each page covers daily work, role levels, honest trade-offs, free resources, hands-on practice and interview readiness.</p>
          </div>
        </div>
        {"".join(family_sections_html)}
      </section>

      <section id="start-here" class="section-block">
        <div class="section-header">
          <div>
            <h2>Cross-cutting guides</h2>
            <p>Practical advice for breaking in, preparing for interviews, working with AI and advancing to senior roles.</p>
          </div>
        </div>
        <div class="guides-grid">{guides_cards_html}</div>
      </section>
    </div>
    """

    (out_dir / "index.html").write_text(
        render_shell(
            title="Overview",
            description="A map of careers in information security, cybersecurity and AI security: what each path involves, how people get in, how they progress, and where to learn, mostly for free.",
            site_root="./",
            active_nav="home",
            body_html=home_body,
            canonical_path="",
        ),
        encoding="utf-8",
    )

    # 6. Render Interactive Path Finder (finder.html)
    work_style_buttons = "\n              ".join(
        f'<button type="button" class="choice-btn" data-q="workStyle" data-val="{html.escape(key, quote=True)}" aria-pressed="false">{html.escape(label)}</button>'
        for key, label in work_style_options
    )
    finder_body = f"""
    <div class="page-shell">
      <div class="tool-header">
        <p class="hero-eyebrow">Interactive decision aid</p>
        <h1>Path Finder</h1>
        <p>Answer any combination of the five questions below to rank all {len(paths_data)} paths. None of these choices is permanent—use your top two or three results to try a weekend of free practice.</p>
      </div>

      <div id="path-finder-app" class="finder-grid">
        <div class="finder-panel">
          <div class="q-block">
            <p class="q-label">1. What kind of work draws you in most?</p>
            <div class="choice-group">
              {work_style_buttons}
            </div>
          </div>

          <div class="q-block">
            <p class="q-label">2. How much do you want to code?</p>
            <div class="choice-group">
              <button type="button" class="choice-btn" data-q="coding" data-val="daily" aria-pressed="false">Daily, seriously</button>
              <button type="button" class="choice-btn" data-q="coding" data-val="regularly" aria-pressed="false">Regularly, for automation</button>
              <button type="button" class="choice-btn" data-q="coding" data-val="occasionally" aria-pressed="false">Occasionally, scripts &amp; queries</button>
              <button type="button" class="choice-btn" data-q="coding" data-val="rarely" aria-pressed="false">Rarely</button>
            </div>
          </div>

          <div class="q-block">
            <p class="q-label">3. How do you feel about shifts and emergency on-call?</p>
            <div class="choice-group">
              <button type="button" class="choice-btn" data-q="onCall" data-val="office-hours" aria-pressed="false">Prefer mostly office hours</button>
              <button type="button" class="choice-btn" data-q="onCall" data-val="shifts-ok" aria-pressed="false">Fine with shifts &amp; rapid response</button>
            </div>
          </div>

          <div class="q-block">
            <p class="q-label">4. What is your current background?</p>
            <div class="choice-group">
              <button type="button" class="choice-btn" data-q="background" data-val="new-to-tech" aria-pressed="false">New to tech / career changer</button>
              <button type="button" class="choice-btn" data-q="background" data-val="it-ops" aria-pressed="false">IT support, sysadmin or networking</button>
              <button type="button" class="choice-btn" data-q="background" data-val="dev-data" aria-pressed="false">Software or data engineering</button>
              <button type="button" class="choice-btn" data-q="background" data-val="cloud-devops" aria-pressed="false">Cloud or DevOps engineering</button>
              <button type="button" class="choice-btn" data-q="background" data-val="audit-legal" aria-pressed="false">Audit, compliance or legal</button>
              <button type="button" class="choice-btn" data-q="background" data-val="education-comms" aria-pressed="false">Education, learning design or communications</button>
              <button type="button" class="choice-btn" data-q="background" data-val="ml-ai" aria-pressed="false">Data science or ML engineering</button>
              <button type="button" class="choice-btn" data-q="background" data-val="industrial" aria-pressed="false">Control, electrical or embedded engineering</button>
              <button type="button" class="choice-btn" data-q="background" data-val="in-security" aria-pressed="false">Already working in security</button>
            </div>
          </div>

          <div class="q-block">
            <p class="q-label">5. What stage are you targeting right now?</p>
            <div class="choice-group">
              <button type="button" class="choice-btn" data-q="entryPref" data-val="beginner" aria-pressed="false">Prioritise beginner-friendly entry points</button>
              <button type="button" class="choice-btn" data-q="entryPref" data-val="specialist" aria-pressed="false">Open to mid-career &amp; specialist roles</button>
            </div>
          </div>

          <button id="finder-reset" type="button" class="btn btn-secondary" style="margin-top:6px;">Reset answers</button>
        </div>

        <div id="finder-results" class="results-panel" aria-live="polite"></div>
      </div>
    </div>
    """
    (out_dir / "finder.html").write_text(
        render_shell(
            title="Path Finder",
            description=f"Interactive decision tool to compare all {len(paths_data)} cybersecurity and AI security career paths by work style, coding level, on-call tolerance and background.",
            site_root="./",
            active_nav="finder",
            body_html=finder_body,
            canonical_path="finder.html",
            include_tools_js=True,
        ),
        encoding="utf-8",
    )

    # 7. Render Filterable Certifications Explorer (certifications.html)
    certs_without_bypath = re.sub(
        r"\n## By path\n.*?(?=\n## )", "\n", certs_text, flags=re.S
    )
    certs_prose_html, _ = render_markdown(
        certs_without_bypath, Path("guides/certifications.md"), strip_footer=True, strip_h1=True
    )
    certs_prose_html = certs_prose_html.replace('href="../', 'href="')

    family_options = "".join(
        f'<option value="{html.escape(f)}">{html.escape(f)}</option>' for f in FAMILY_ORDER
    )
    certs_body = f"""
    <div class="page-shell">
      <div class="tool-header">
        <p class="hero-eyebrow">Updated {html.escape(latest_updated)}</p>
        <h1>Certifications Explorer</h1>
        <p>Filter certifications across all {len(paths_data)} paths by keyword, path family or experience level. One entry-level certification helps get past screening; hands-on work gets you hired.</p>
      </div>

      <section id="certs-explorer-app">
        <div class="filter-bar">
          <input id="cert-search" class="filter-input" type="search" placeholder="Filter by cert, issuer or path (e.g. OSCP, GIAC, SecAI+, Cloud)…" aria-label="Filter certifications">
          <select id="cert-family" class="filter-select" aria-label="Filter by path family">
            <option value="all">All families</option>
            {family_options}
          </select>
          <div class="filter-pills" role="group" aria-label="Filter by level">
            <button type="button" class="choice-btn" data-level="all" aria-pressed="true">All levels</button>
            <button type="button" class="choice-btn" data-level="starting" aria-pressed="false">Starting</button>
            <button type="button" class="choice-btn" data-level="building" aria-pressed="false">Building</button>
            <button type="button" class="choice-btn" data-level="advanced" aria-pressed="false">Advanced</button>
          </div>
        </div>
        <p id="cert-count" class="filter-count"></p>
        <div class="table-wrap">
          <table class="data-table">
            <thead>
              <tr>
                <th>Certification</th>
                <th>Level</th>
                <th>Path</th>
                <th>Family</th>
              </tr>
            </thead>
            <tbody id="cert-tbody"></tbody>
          </table>
        </div>
      </section>

      <section class="prose" style="max-width:840px;margin-top:44px;">
        {certs_prose_html}
      </section>
    </div>
    """
    (out_dir / "certifications.html").write_text(
        render_shell(
            title="Certifications Explorer",
            description="Searchable, filterable matrix of cybersecurity and AI security certifications by career path and experience level.",
            site_root="./",
            active_nav="certifications",
            body_html=certs_body,
            canonical_path="certifications.html",
            include_tools_js=True,
        ),
        encoding="utf-8",
    )

    # 8. Render Interactive Career Transition Map (map.html)
    map_body = """
    <div class="page-shell">
      <div class="tool-header">
        <p class="hero-eyebrow">Interactive career graph</p>
        <h1>Career Transition Map</h1>
        <p>Select any path below to highlight its direct neighbouring paths and see documented transitions—what carries over and what to add when moving sideways or up.</p>
      </div>

      <div id="transition-map-app" class="map-layout">
        <div id="map-board" class="map-board" aria-label="Security career paths by family"></div>
        <aside id="map-inspector" class="map-inspector" aria-live="polite"></aside>
      </div>
    </div>
    """
    (out_dir / "map.html").write_text(
        render_shell(
            title="Career Transition Map",
            description="Interactive map of cybersecurity career paths showing neighbouring roles and what carries over when transitioning.",
            site_root="./",
            active_nav="map",
            body_html=map_body,
            canonical_path="map.html",
            include_tools_js=True,
        ),
        encoding="utf-8",
    )

    # 9. Render Interactive Interview Prep Question Bank (interviews.html)
    stages_rows_html = "".join(
        "<tr>"
        f"<td><strong>{html.escape(st['stage'])}</strong></td>"
        f"<td>{html.escape(st['length'])}</td>"
        f"<td>{html.escape(st['tests'])}</td>"
        f"<td>{html.escape(st['how_to_pass'])}</td>"
        "</tr>"
        for st in interviews_data["stages"]
    )
    interviews_body = f"""
    <div class="page-shell">
      <div class="tool-header">
        <p class="hero-eyebrow">Interactive interview practice</p>
        <h1>Interview Preparation</h1>
        <p>Drill {len(interviews_data["questions"])} real-world security interview questions across universal fundamentals, live scripting, every path family and behavioural rounds. Talk through your answer aloud first, then reveal the model answer and common failure points.</p>
        <div class="hero-actions" style="margin-top:16px;">
          <a class="btn btn-secondary" href="guides/interview-preparation.html#what-to-prepare-and-cover">2-week prep plan &amp; checklist</a>
          <a class="btn btn-secondary" href="guides/interview-preparation.html#points-of-failure-why-strong-candidates-get-rejected">All points of failure</a>
          <a class="btn btn-secondary" href="guides/interviews-and-portfolios.html">Portfolios &amp; take-homes</a>
        </div>
      </div>

      <details class="stages-panel">
        <summary class="stages-summary">
          <span><strong>How security interview loops work</strong> — {len(interviews_data["stages"])} typical stages, what each tests &amp; how to pass</span>
          <span class="qa-chevron" aria-hidden="true">Show stages ▾</span>
        </summary>
        <div class="stages-body">
          <div class="table-wrap">
            <table class="data-table">
              <thead>
                <tr><th>Stage</th><th>Length</th><th>What it actually tests</th><th>How to pass it</th></tr>
              </thead>
              <tbody>{stages_rows_html}</tbody>
            </table>
          </div>
        </div>
      </details>

      <div id="interview-prep-app">
        <div class="qa-progress-bar" aria-label="Practice progress">
          <div class="qa-progress-meta">
            <span id="qa-progress-text">0 / {len(interviews_data["questions"])} practised</span>
            <div class="qa-progress-controls">
              <label class="qa-checkbox-label"><input id="qa-hide-practised" type="checkbox"> Hide practised</label>
              <button id="qa-reset-progress" type="button" class="qa-text-btn">Reset</button>
            </div>
          </div>
          <div class="qa-progress-track" role="progressbar" aria-valuemin="0" aria-valuemax="{len(interviews_data["questions"])}" aria-valuenow="0">
            <div id="qa-progress-fill" class="qa-progress-fill" style="width:0%;"></div>
          </div>
        </div>

        <div class="filter-bar">
          <input id="qa-search" class="filter-input" type="search" placeholder="Filter by topic, keyword, vulnerability or role (e.g. SSRF, PowerShell, IAM, DPIA, board)…" aria-label="Search interview questions">
          <select id="qa-category" class="filter-select" aria-label="Filter by category">
            <option value="all">All categories</option>
          </select>
          <select id="qa-level" class="filter-select" aria-label="Filter by seniority level">
            <option value="all">All levels</option>
            <option value="Entry">Entry</option>
            <option value="Mid">Mid-level</option>
            <option value="Senior">Senior / Leadership</option>
          </select>
          <button id="qa-mock-btn" type="button" class="btn btn-primary">Mock me (random)</button>
          <button id="qa-toggle-all" type="button" class="btn btn-secondary">Reveal all answers</button>
        </div>

        <div id="qa-pills" class="qa-pills" role="group" aria-label="Quick category filter"></div>
        <div id="qa-count" class="filter-count"></div>
        <div id="qa-list" class="qa-list" aria-live="polite"></div>

        <section class="section-block" style="margin-top:40px;">
          <div class="section-header">
            <div>
              <h2>Common points of failure</h2>
              <p>Why capable candidates still get rejected across every stage of the loop. <a href="guides/interview-preparation.html#points-of-failure-why-strong-candidates-get-rejected">Read full breakdown →</a></p>
            </div>
          </div>
          <div id="qa-failures-grid" class="qa-failures-grid"></div>
        </section>
      </div>
    </div>
    """
    (out_dir / "interviews.html").write_text(
        render_shell(
            title="Interview Preparation",
            description="Interactive cybersecurity interview question bank with model answers, preparation plan and common points of failure across all career paths.",
            site_root="./",
            active_nav="interviews",
            body_html=interviews_body,
            canonical_path="interviews.html",
            include_tools_js=True,
        ),
        encoding="utf-8",
    )

    # 9b. Render Interactive 90-Day Study Plan Generator (study-plan.html)
    sp_optgroups: list[str] = []
    for fam in FAMILY_ORDER:
        fam_paths = [p for p in paths_data if p["family"] == fam]
        if not fam_paths:
            continue
        opts = "".join(
            f'<option value="{html.escape(p["slug"], quote=True)}">{html.escape(p["title"])}</option>'
            for p in fam_paths
        )
        sp_optgroups.append(f'<optgroup label="{html.escape(fam, quote=True)}">{opts}</optgroup>')

    study_plan_body = f"""
    <div class="page-shell">
      <div class="tool-header">
        <p class="hero-eyebrow">Interactive 12-week roadmap</p>
        <h1>90-Day Study Plan</h1>
        <p>Select any of the {len(paths_data)} career paths, your starting level and weekly hours to build a structured 12-week roadmap populated directly from each path&rsquo;s free learning resources, hands-on labs, certifications and readiness milestones.</p>
      </div>

      <div id="study-plan-app">
        <div class="sp-controls" aria-label="Study plan options">
          <div class="sp-control-group sp-control-path">
            <label class="sp-label" for="sp-path">Career path</label>
            <select id="sp-path" class="filter-select" aria-label="Select career path">
              {"".join(sp_optgroups)}
            </select>
          </div>
          <div class="sp-control-group">
            <span class="sp-label">Starting level</span>
            <div class="filter-pills" role="group" aria-label="Starting level">
              <button type="button" class="choice-btn" data-sp-level="beginner" aria-pressed="true">Beginner</button>
              <button type="button" class="choice-btn" data-sp-level="intermediate" aria-pressed="false">Intermediate</button>
            </div>
          </div>
          <div class="sp-control-group">
            <span class="sp-label">Weekly commitment</span>
            <div class="filter-pills" role="group" aria-label="Weekly commitment">
              <button type="button" class="choice-btn" data-sp-hours="5" aria-pressed="false">5 hrs/week</button>
              <button type="button" class="choice-btn" data-sp-hours="10" aria-pressed="true">10 hrs/week</button>
              <button type="button" class="choice-btn" data-sp-hours="15" aria-pressed="false">15+ hrs/week</button>
            </div>
          </div>
        </div>

        <div class="qa-progress-bar sp-progress-bar" aria-label="Study plan progress">
          <div class="qa-progress-meta">
            <span id="sp-progress-text">0 / 0 tasks completed (0%)</span>
            <div class="qa-progress-controls">
              <button id="sp-copy-md" type="button" class="btn btn-secondary sp-action-btn">Copy as Markdown</button>
              <button id="sp-print" type="button" class="btn btn-secondary sp-action-btn">Print</button>
              <button id="sp-reset" type="button" class="qa-text-btn">Reset progress</button>
            </div>
          </div>
          <div id="sp-progress-track" class="qa-progress-track" role="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0">
            <div id="sp-progress-fill" class="qa-progress-fill" style="width:0%;"></div>
          </div>
        </div>

        <div id="sp-summary" class="sp-summary"></div>
        <div id="sp-phases" class="sp-phases" aria-live="polite"></div>
      </div>
    </div>
    """
    (out_dir / "study-plan.html").write_text(
        render_shell(
            title="90-Day Study Plan",
            description=f"Interactive 12-week (90-day) cybersecurity study plan generator across all {len(paths_data)} career paths with progress tracking, free resources, labs and Markdown export.",
            site_root="./",
            active_nav="study-plan",
            body_html=study_plan_body,
            canonical_path="study-plan.html",
            include_tools_js=True,
        ),
        encoding="utf-8",
    )

    # 10. Render branded 404.html for GitHub Pages (root-absolute links so nested 404s load cleanly)
    not_found_body = f"""
    <div class="page-shell">
      <div class="not-found-box">
        <p class="hero-eyebrow">404 · Page not found</p>
        <h1 style="font-family:var(--font-serif);margin:0 0 12px;font-size:2rem;">That page does not exist here.</h1>
        <p style="color:var(--ink-secondary);margin:0 0 22px;">
          The link may have moved or been typed incorrectly. Use search or jump straight to one of the main sections below.
        </p>
        <div class="hero-actions">
          <a class="btn btn-primary" href="{SITE_ROOT_PATH}index.html">Back to Overview</a>
          <button class="btn btn-secondary" type="button" data-open-search>Search site (/)</button>
          <a class="btn btn-secondary" href="{SITE_ROOT_PATH}finder.html">Path Finder</a>
        </div>
      </div>
    </div>
    """
    (out_dir / "404.html").write_text(
        render_shell(
            title="Page not found",
            description="The requested page could not be found on Security Career Paths.",
            site_root=SITE_ROOT_PATH,
            active_nav="",
            body_html=not_found_body,
            canonical_path="404.html",
        ),
        encoding="utf-8",
    )

    # 11. Generate sitemap.xml and robots.txt for search engines
    sitemap_paths = [
        "",
        "finder.html",
        "study-plan.html",
        "certifications.html",
        "map.html",
        "interviews.html",
        *(p["url"] for p in paths_data),
        *(g["url"] for g in guides_data),
    ]
    url_nodes = "\n".join(
        f"  <url><loc>{html.escape(SITE_BASE_URL + rel)}</loc></url>"
        for rel in sitemap_paths
    )
    (out_dir / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{url_nodes}\n"
        "</urlset>\n",
        encoding="utf-8",
    )
    (out_dir / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\n\nSitemap: {SITE_BASE_URL}sitemap.xml\n",
        encoding="utf-8",
    )


def check_built_site(out_dir: Path) -> list[str]:
    """Verify generated HTML links, anchors, SEO files, CSS variables, and structured JSON completeness."""
    errors: list[str] = []

    for req_file in (
        "404.html",
        "sitemap.xml",
        "robots.txt",
        "interviews.html",
        "study-plan.html",
        "assets/favicon.svg",
        "assets/og-card.jpg",
    ):
        if not (out_dir / req_file).exists():
            errors.append(f"Missing required site asset/file: {req_file}")

    # Verify 404.html uses root-absolute /security-career-paths/ for site_root, assets and links
    not_found_file = out_dir / "404.html"
    if not_found_file.exists():
        nf_text = not_found_file.read_text(encoding="utf-8")
        if f'<meta name="site-root" content="{SITE_ROOT_PATH}">' not in nf_text:
            errors.append(f"404.html: expected root-absolute site-root '{SITE_ROOT_PATH}'")
        if f'href="{SITE_ROOT_PATH}assets/styles.css"' not in nf_text:
            errors.append(f"404.html: expected root-absolute stylesheet '{SITE_ROOT_PATH}assets/styles.css'")
        if f'src="{SITE_ROOT_PATH}assets/app.js"' not in nf_text:
            errors.append(f"404.html: expected root-absolute script '{SITE_ROOT_PATH}assets/app.js'")
        for href in re.findall(r'href="([^"]+)"', nf_text):
            if re.match(r"^(https?://|mailto:|javascript:|#)", href):
                continue
            if not href.startswith(SITE_ROOT_PATH):
                errors.append(f"404.html: non-root-absolute href '{href}' (expected prefix '{SITE_ROOT_PATH}')")

    # Verify every CSS custom property referenced via var(--...) is defined in styles.css
    css_file = out_dir / "assets" / "styles.css"
    if css_file.exists():
        css_text = css_file.read_text(encoding="utf-8")
        defined_vars = set(re.findall(r"(--[a-z0-9-]+)\s*:", css_text))
        used_vars = set(re.findall(r"var\(\s*(--[a-z0-9-]+)", css_text))
        for missing_var in sorted(used_vars - defined_vars):
            errors.append(f"assets/styles.css: undefined CSS custom property '{missing_var}'")

    for json_name in (
        "paths.json",
        "guides.json",
        "certifications.json",
        "transitions.json",
        "interviews.json",
        "study-plans.json",
        "search-index.json",
    ):
        jp = out_dir / "data" / json_name
        if not jp.exists():
            errors.append(f"Missing generated data file: {jp}")
            continue
        parsed = json.loads(jp.read_text(encoding="utf-8"))
        if not parsed:
            errors.append(f"Empty JSON dataset: {jp}")

    # Verify interviews.json completeness
    valid_interview_categories: set[str] = set()
    interviews_json = out_dir / "data" / "interviews.json"
    if interviews_json.exists():
        idata = json.loads(interviews_json.read_text(encoding="utf-8"))
        valid_interview_categories = {c.get("slug", "") for c in idata.get("categories", []) if c.get("slug")}
        qs = idata.get("questions", [])
        if len(qs) < 40:
            errors.append(f"data/interviews.json: expected at least 40 questions, found {len(qs)}")
        valid_levels = {"Entry", "Mid", "Senior"}
        for q in qs:
            qid = q.get("id", "<unknown>")
            if q.get("level") not in valid_levels:
                errors.append(f"data/interviews.json: question '{qid}' has invalid level '{q.get('level')}'")
            for field in ("question", "testing", "answer", "answer_html", "failures", "failures_html"):
                if not q.get(field):
                    errors.append(f"data/interviews.json: question '{qid}' missing '{field}'")
            if "<ul class=\"qa-answer-steps\">" not in (q.get("answer_html") or ""):
                errors.append(f"data/interviews.json: question '{qid}' answer_html missing structured bullet steps")
        if not idata.get("stages"):
            errors.append("data/interviews.json: missing interview stages")
        if not idata.get("failure_groups"):
            errors.append("data/interviews.json: missing failure_groups")

    # Verify structured metadata completeness & live job-crawler links for all 20 paths
    paths_json = out_dir / "data" / "paths.json"
    valid_path_slugs: set[str] = set()
    if paths_json.exists():
        paths_list = json.loads(paths_json.read_text(encoding="utf-8"))
        for p in paths_list:
            slug = p.get("slug", "<unknown>")
            valid_path_slugs.add(slug)
            if slug not in PATH_JOB_QUERIES:
                errors.append(f"scripts/build_site.py: '{slug}' missing from PATH_JOB_QUERIES mapping")
            job_url = p.get("job_search_url", "")
            if not job_url.startswith(f"{JOB_CRAWLER_BASE_URL}?q="):
                errors.append(f"data/paths.json: '{slug}' missing valid ai-job-crawler deep link")
            if not p.get("work_styles"):
                errors.append(f"data/paths.json: '{slug}' has empty work_styles (check choosing-a-path.md mapping)")
            if not p.get("coding_level"):
                errors.append(f"data/paths.json: '{slug}' has empty coding_level")
            if not p.get("frameworks"):
                errors.append(f"data/paths.json: '{slug}' has empty frameworks")
            if not p.get("neighbours"):
                errors.append(f"data/paths.json: '{slug}' has empty neighbours")
            if len(p.get("trade_offs") or []) < 3:
                errors.append(f"data/paths.json: '{slug}' has fewer than 3 trade_offs")
            if len(p.get("ready_to_apply") or []) < 3:
                errors.append(f"data/paths.json: '{slug}' has fewer than 3 ready_to_apply items")

            path_html_file = out_dir / "paths" / f"{slug}.html"
            if path_html_file.exists():
                phtml = path_html_file.read_text(encoding="utf-8")
                if f'href="{JOB_CRAWLER_BASE_URL}?q=' not in phtml:
                    errors.append(
                        f"paths/{slug}.html: missing live job-crawler deep link ('{JOB_CRAWLER_BASE_URL}?q=...')"
                    )

    # Verify study-plans.json completeness across all paths
    study_plans_json = out_dir / "data" / "study-plans.json"
    if study_plans_json.exists():
        sp_data = json.loads(study_plans_json.read_text(encoding="utf-8"))
        plans = sp_data.get("plans", [])
        if len(plans) != len(valid_path_slugs):
            errors.append(
                f"data/study-plans.json: expected {len(valid_path_slugs)} plans, found {len(plans)}"
            )
        for plan in plans:
            pslug = plan.get("slug", "<unknown>")
            if not plan.get("learn_resources"):
                errors.append(f"data/study-plans.json: '{pslug}' has empty learn_resources")
            if not plan.get("practice_tasks"):
                errors.append(f"data/study-plans.json: '{pslug}' has empty practice_tasks")
            if not plan.get("ready_milestones"):
                errors.append(f"data/study-plans.json: '{pslug}' has empty ready_milestones")
            if not str(plan.get("job_search_url", "")).startswith(f"{JOB_CRAWLER_BASE_URL}?q="):
                errors.append(f"data/study-plans.json: '{pslug}' missing valid job_search_url")

    # Verify certifications.json has no placeholder/prose rows
    certs_json = out_dir / "data" / "certifications.json"
    if certs_json.exists():
        for entry in json.loads(certs_json.read_text(encoding="utf-8")).get("entries", []):
            name_l = entry.get("name", "").lower()
            for bad in ("no standard certification", "counts most", "the field is new", "an mba or equivalent"):
                if bad in name_l:
                    errors.append(
                        f"data/certifications.json: non-certification prose leaked into cert name '{entry['name']}' ({entry['path_slug']})"
                    )

    html_files = sorted(out_dir.rglob("*.html"))
    if len(html_files) < 30:
        errors.append(f"Expected at least 30 generated HTML pages, found {len(html_files)}")

    id_cache: dict[Path, set[str]] = {}
    for hf in html_files:
        text = hf.read_text(encoding="utf-8")
        id_cache[hf.resolve()] = set(re.findall(r'\bid="([^"]+)"', text))

    for hf in html_files:
        text = hf.read_text(encoding="utf-8")
        for href in re.findall(r'href="([^"]+)"', text):
            if re.match(r"^(https?://|mailto:|javascript:)", href):
                continue
            path_part, _, anchor = href.partition("#")
            path_part, _, query_part = path_part.partition("?")
            if path_part.startswith(SITE_ROOT_PATH):
                target = (out_dir / path_part[len(SITE_ROOT_PATH) :]).resolve()
            elif path_part.startswith("/"):
                errors.append(f"{hf.relative_to(out_dir)}: unexpected root-absolute href '{href}'")
                continue
            else:
                target = (hf.parent / path_part).resolve() if path_part else hf.resolve()
            if not target.exists():
                errors.append(f"{hf.relative_to(out_dir)}: broken internal href '{href}'")
                continue
            if anchor and target.suffix == ".html":
                ids = id_cache.get(target, set())
                if anchor not in ids:
                    errors.append(f"{hf.relative_to(out_dir)}: missing anchor '#{anchor}' in '{href}'")
            if target.name == "interviews.html" and query_part and valid_interview_categories:
                cat_match = re.search(r"(?:^|&)category=([^&]+)", query_part)
                if cat_match and cat_match.group(1) not in valid_interview_categories:
                    errors.append(
                        f"{hf.relative_to(out_dir)}: unknown interviews.html category '{cat_match.group(1)}' in '{href}'"
                    )
            if target.name == "study-plan.html" and query_part and valid_path_slugs:
                path_match = re.search(r"(?:^|&)path=([^&]+)", query_part)
                if path_match and path_match.group(1) not in valid_path_slugs:
                    errors.append(
                        f"{hf.relative_to(out_dir)}: unknown study-plan.html path '{path_match.group(1)}' in '{href}'"
                    )

    # Verify all search-index URLs and anchors resolve inside built HTML files
    search_json = out_dir / "data" / "search-index.json"
    if search_json.exists():
        for item in json.loads(search_json.read_text(encoding="utf-8")):
            url = item.get("url", "")
            path_part, _, anchor = url.partition("#")
            target = (out_dir / path_part).resolve()
            if not target.exists():
                errors.append(f"data/search-index.json: broken url '{url}'")
            elif anchor and target.suffix == ".html":
                ids = id_cache.get(target, set())
                if anchor not in ids:
                    errors.append(f"data/search-index.json: missing anchor '#{anchor}' in '{url}'")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Build security-career-paths static site.")
    parser.add_argument("--out", default="dist", help="Output directory (default: dist)")
    parser.add_argument("--check", action="store_true", help="Verify generated HTML links and JSON datasets")
    args = parser.parse_args()

    out_dir = (ROOT / args.out).resolve()
    build_site(out_dir)

    html_count = len(list(out_dir.rglob("*.html")))
    json_count = len(list((out_dir / "data").glob("*.json")))
    try:
        display_out = out_dir.relative_to(ROOT)
    except ValueError:
        display_out = out_dir
    print(f"Built static site in {display_out}: {html_count} HTML pages, {json_count} JSON datasets.")

    if args.check:
        errors = check_built_site(out_dir)
        if errors:
            for err in errors:
                print(f"ERROR: {err}", file=sys.stderr)
            print(f"\nSite check failed with {len(errors)} error(s).", file=sys.stderr)
            return 1
        print("Site check passed: all generated HTML links, anchors and JSON datasets are valid.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

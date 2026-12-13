#!/usr/bin/env python3
"""Generate a compact static full-text section search index for the CorelliaLab research corpus.

Outputs `research/search-index.json` (used client-side by the global ⌘K / '/' search palette
in `research/papers.js` on GitHub Pages with zero backend).

Usage:
    python3 research/build_search_index.py
"""

from __future__ import annotations

import json
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT_PATH = ROOT / "research" / "search-index.json"


def slugify(text: str) -> str:
    s = re.sub(r"[*_`]", "", str(text or "")).lower()
    s = re.sub(r"[^\w\s-]", "", s)
    s = re.sub(r"[\s_-]+", "-", s)
    return s.strip("-")


def clean_markdown(raw: str) -> str:
    """Strip fenced diagrams/code noise, markdown punctuation, and excess whitespace while preserving technical terms."""
    # Remove mermaid blocks completely (labels are noisy for prose snippets)
    txt = re.sub(r"```mermaid[\s\S]*?```", " ", raw)
    # Keep short code fence content stripped of backticks
    txt = re.sub(r"```[a-zA-Z0-9_-]*\n?", " ", txt)
    # Replace markdown links [label](url) with label
    txt = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", txt)
    # Remove HTML tags
    txt = re.sub(r"<[^>]+>", " ", txt)
    # Remove table divider lines
    txt = re.sub(r"^\|(?:\s*:?-{2,}:?\s*\|)+\s*$", " ", txt, flags=re.MULTILINE)
    # Strip markdown formatting markers while preserving underscores inside identifiers (W_mot, B5_LTM)
    txt = re.sub(r"[#*>`|~]", " ", txt)
    txt = re.sub(r"\$\$?", " ", txt)
    txt = re.sub(r"\\[a-zA-Z]+", " ", txt)
    txt = re.sub(r"[{}]", " ", txt)
    txt = re.sub(r"\s+", " ", txt).strip()
    return txt


def load_manifest() -> list[dict]:
    """Read ALL_DOCS directly from research/papers.js via Node to stay 100% single-source-of-truth."""
    js = (
        "global.window = {};"
        "require('./research/papers.js');"
        "console.log(JSON.stringify(window.DexteritySite.ALL_DOCS.map(d => ({"
        "slug: d.slug, num: d.num, badge: d.badge || ('Paper ' + d.num), "
        "kind: d.kind || 'paper', shortTitle: d.shortTitle, title: d.title, "
        "repoPath: window.DexteritySite.getDocPath(d)"
        "}))));"
    )
    out = subprocess.check_output(["node", "-e", js], cwd=ROOT, text=True)
    return json.loads(out)


def split_sections(md: str) -> list[dict]:
    """Split markdown into heading-anchored chunks matching reader.html heading ID generation."""
    lines = md.replace("\r\n", "\n").split("\n")
    h1_count = sum(1 for ln in lines if re.match(r"^#\s+", ln))
    multi_h1 = h1_count > 1

    chunks: list[dict] = []
    used_ids: dict[str, int] = {}
    cur_heading = "Overview"
    cur_slug = ""
    cur_lines: list[str] = []

    heading_pat = re.compile(r"^(#{1,3})\s+(.+?)\s*$")
    in_fence = False

    def flush() -> None:
        body = clean_markdown("\n".join(cur_lines))
        if body or cur_slug:
            # Cap extremely long chunks cleanly at 2800 chars while preserving full keyword density
            chunks.append(
                {
                    "h": re.sub(r"[*_`]", "", cur_heading).strip(),
                    "id": cur_slug,
                    "t": body[:2800],
                }
            )

    for ln in lines:
        if ln.strip().startswith("```"):
            in_fence = not in_fence
            cur_lines.append(ln)
            continue
        if not in_fence:
            m = heading_pat.match(ln)
            if m:
                level = len(m.group(1))
                text = m.group(2).strip()
                # Match reader.html heading split logic
                if level == 1 and not multi_h1:
                    cur_lines.append(text)
                    continue
                flush()
                base = slugify(text)
                cnt = used_ids.get(base, 0)
                used_ids[base] = cnt + 1
                cur_slug = base if cnt == 0 else f"{base}-{cnt + 1}"
                cur_heading = text
                cur_lines = []
                continue
        cur_lines.append(ln)

    flush()
    return chunks


def main() -> int:
    docs = load_manifest()
    records = []
    total_chunks = 0
    for d in docs:
        p = ROOT / d["repoPath"]
        if not p.exists():
            print(f"ERROR: missing {p}", file=sys.stderr)
            return 1
        md = p.read_text(encoding="utf-8")
        chunks = split_sections(md)
        total_chunks += len(chunks)
        records.append(
            {
                "slug": d["slug"],
                "badge": d["badge"],
                "kind": d["kind"],
                "short": d["shortTitle"],
                "title": d["title"],
                "chunks": chunks,
            }
        )

    payload = {"version": 1, "docs": records}
    OUT_PATH.write_text(
        json.dumps(payload, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )
    size_kb = OUT_PATH.stat().st_size / 1024.0
    print(
        f"Built {OUT_PATH.relative_to(ROOT)}: {len(records)} docs, {total_chunks} section chunks ({size_kb:.1f} KB)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

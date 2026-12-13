# Research Corpus Hub (`research/`)

Static, zero-build-step frontend powering the CorelliaLab Dexterity research library on GitHub Pages.

## Files

- **`papers.js`** — **Single source of truth** for all monographs (`PAPERS`), companion notes/consultations/specs (`COMPANION_DOCS`), live demos/diagrams (`INTERACTIVE_RESOURCES`), thematic arcs (`ARCS`), curated reading tracks (`READING_TRACKS`), and the auto-injected global `⌘K` / `/` full-text command palette.
- **`index.html`** — Split-Pane Research Workbench + 100% data-driven 3-Lane Corpus Evolution Map (`?view=map`). Auto-computes SVG node placement, dynamic canvas width, generation pills, and collision-free corridor edge routing directly from `papers.js`.
- **`reader.html`** — Markdown + KaTeX + Mermaid v11 monograph reader with breadcrumb switcher and sticky dual-mode sidebar (`On This Page` / `All Docs`).
- **`site.css`** — Shared dark/light design tokens and responsive layout rules loaded across `/research/`, `/architecture/`, and `/demos/*/`.
- **`build_search_index.py`** → **`search-index.json`** — Builds the compact section-level full-text search index directly from `papers.js` (zero pip dependencies; stdlib Python + Node).

## Adding New Papers, Notes, or Live Labs

1. Add your `.md` file in `paper/` or `architecture/`.
2. Add **one entry** to `PAPERS`, `COMPANION_DOCS`, or `INTERACTIVE_RESOURCES` in [`papers.js`](papers.js) (see [`../AGENTS.md`](../AGENTS.md) for the exact schema; omitted optional fields like `arc`, `orderLatest`, `dependsOn`, and `mapLabel` auto-normalize safely).
3. *(Optional locally; automatic on push via `.github/workflows/pages.yml`)* Run:
   ```bash
   python3 research/build_search_index.py
   ```
4. The new entry automatically appears in:
   - Library Workbench left rail, inspector, version/topic filters, and `Latest First` sort
   - 3-Lane Evolution Map (`research/?view=map`) with auto-laid-out node & dependency edges
   - Reader `All Docs` sidebar and Prev/Next document navigation
   - Global `⌘K` / `/` full-text search palette across all site pages

# Contributor & Agent Guide — CorelliaLab / Dexterity

Quick reference for humans and coding agents working in this repository.

## 1. Adding a New Monograph, Design Note, Consultation, Spec, or Demo

The Research Corpus Workbench (`research/`), Interactive Evolution Map (`research/?view=map`), Reader sidebar (`research/reader.html`), and site-wide `⌘K` / `/` full-text search are **100% data-driven from a single manifest**: [`research/papers.js`](research/papers.js).

To add a new document so it appears everywhere automatically:

1. **Write the Markdown file** in `paper/` (for monographs/consultations) or `architecture/` (for design notes).
2. **Add one entry** to [`research/papers.js`](research/papers.js):
   - Append to `PAPERS` for a new monograph (`Paper 16+`), or
   - Append to `COMPANION_DOCS` for a Design Note (`kind: 'note'`), External Consultation (`kind: 'consultation'`), or Spec (`kind: 'spec'`), or
   - Append to `INTERACTIVE_RESOURCES` for a new live demo/diagram (`Demo 07+`).
3. **Minimal vs. Full Entry Schema** (all optional fields auto-normalize with safe defaults if omitted):
   ```js
   {
     // Required core fields
     num: '16',                          // or 'N03' / 'C02' / 'S02' in COMPANION_DOCS
     slug: 'my-new-paper-slug',
     file: 'My_New_Paper.md',            // defaults to paper/<file>; set repoPath if in architecture/ or root
     shortTitle: '16 · Short Label',
     title: 'Full Paper Title',
     summary: '2–3 sentence abstract shown in Workbench & Evolution Map inspector.',
     words: 4500,
     readMin: 20,
     sections: [
       { title: '1. Introduction', slug: '1-introduction' }
     ],

     // Optional enrichment fields (auto-defaulted if omitted!)
     pillar: 'Key Themes · Mechanisms · Benchmarks',
     arc: 'empirical',                   // 'blueprint' | 'audits' | 'curiosity' | 'empirical' | 'companions'
     versions: ['v2.1'],                 // auto-adds new version chips & Evolution Map generation pills!
     topics: ['Motor Control', 'Memory & Replay'],
     demos: ['demo-05', 'demo-06'],      // cross-linked live demos shown in Workbench inspector
     dependsOn: ['continuous-reflexes-mode-latching-long-range-memory-v2'], // auto-wires Evolution Map edges
     sourceDemos: [],                    // optional: reverse arrow (demo -> note) for empirical discovery notes
     orderLatest: 20,                    // auto-increments above existing max if omitted
     tables: 4,
     diagrams: 2,
     highlights: ['Key Metric 1', 'Key Mechanism 2'],
     mapLabel: 'Short Map Name'          // optional <=16 chars for Evolution Map node; auto-derived from shortTitle
   }
   ```
4. **Full-text search index & cache-busting (automatic in CI!):**
   - You can optionally run `python3 research/build_search_index.py` locally to update `research/search-index.json` before committing.
   - Even if you skip it, [`.github/workflows/pages.yml`](.github/workflows/pages.yml) automatically runs `python3 research/build_search_index.py` and stamps the commit SHA onto `?v=...` query strings on every push to `main`.
5. **Cross-links (optional):** Update `README.md` (and `architecture/README.md` for architecture notes) if appropriate.

### Mermaid Diagram Gotcha (Mermaid v11)
Do **not** begin quoted Mermaid node labels with `"1. "`, `"2. "`, etc. (Mermaid v11 parses leading `1. ` as an unsupported Markdown ordered list on GitHub.com). Use `"Layer 1 · ..."` or `"(1) ..."` instead.

## 2. Architecture & Black-Box Guardrails (Organism / World Code)

If you modify code under `organism/` or `worlds/`:
- Preserve the strictly embodiment-agnostic black-box boundary (`INV-01` / `INV-02`): zero world state leaks into the organism, zero organism internals read by world physics.
- Always run the leak audit before committing:
  ```bash
  python3 tests/verify_blackbox_leak.py
  ```
- See [`research/README.md`](research/README.md) for details on the research hub UI and search index pipeline.

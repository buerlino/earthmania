# Backlog

Status and open work. One line per item; rewrite in place, history lives in git.
Policy and decisions: `EDITORIAL.md`. Rules for AI sessions: `CLAUDE.md`.
Only the owner marks an item done.

## State (2026-12-10)

- **Live** at https://earthmania.org (GitHub Pages via Actions, custom domain,
  HTTPS enforced). Published: the introduction only (`verified`, PR #2).
- **Scope narrowed** to information and statistics (2026-12-01). Mass-flow
  models and the Rust tool are parked in `docs/parked/`.
- **Ledger:** one source file, `data/sources/loc-lccn-2004000125-2016.toml`
  (cited by `src/intro.md`; the worked example for citing a source). Schema
  0.2 adds dataset sources (`docs/sources-and-claims.md`).
- **Tools in place:** `scripts/source-text` (tests pass; checked by hand against
  a live snapshot), research and fact-check agents (`.claude/agents/`), and
  `lab/` with one notebook (`plastic_fate.py`, OWID plastic-fate data, run once
  against the real CSV).
- **No CI checks yet**; only the deploy workflow exists.
- **Drafts:** `src/materials/pet.md` is a skeleton of open research questions,
  paused (2026-12-10) while cement & concrete goes first.
- **PET Switzerland dossier parked** (2026-12-01): too narrow for the PET page.
  Its sources (BAFU, PET-Recycling Schweiz) stay a possible regional example.

## Next steps (in order; each is shown to the owner before the next)

1. **Task 1: Cement and concrete, a global overview** (owner, from
   2026-12-10). The first of Smil's four material pillars (see Ideas). One page
   on cement and concrete worldwide: what they are, how and where they are
   made, where they go, and where the real technical limits sit. Global by
   default; regions only where they differ a lot. Published **section by
   section**, one pull request each. The owner sets the sections and the page's
   path; a skeleton of open research questions, like the PET one, comes first.

   Per section: research agent on that section's questions in the skeleton →
   owner accepts claims into `data/` → owner writes → one fact-checker run →
   verified → into `SUMMARY.md`. **Speed over completeness:** a handful of
   sources per section, one strong global source rather than many, and "no
   reliable global figure found" rather than a long hunt. Industry figures
   (tier C) are fine where nothing better exists: use them, name the interest.
   Starting sources: none yet; the first research run proposes a short list
   (as `docs/pet-sources.md` did for PET).
2. **Footnote check in CI** (AI, alongside task 1; needed before the first
   section's pull request). A script, with a test that fails first: every
   `[^c-…]` exists in the ledger and is not retired; CI fails on mdBook's unused
   footnote warning. Runs on pull requests.
3. **Notebook prints claims**, only once a section uses a dataset source: the
   notebook records the file's `sha256` and prints, for each claim it backs,
   the claim ID and value. Code change with the three checks.
4. **Further checks only as pages need them**, each with a failing test first:
   ledger schema and IDs, quote match, notebook values vs. ledger, house number
   style, internal links and planned markers, freshness.
5. **PET, a global overview** (`src/materials/pet.md`, paused 2026-12-10;
   was task 1 from 2026-12-01). Same method as task 1, sections: what PET is;
   how and where it is made; where it goes; bottlenecks in recycling. Starting
   sources: `docs/pet-sources.md`. Part of the plastics pillar.

## Ideas, not scheduled

- **Smil's four material pillars** as a page series: ammonia, cement & concrete,
  steel, plastics (from a 2026-12-10 handoff proposal). Cement & concrete is
  task 1; PET leads into plastics. Pages stay free-form (`_guidelines.md`).
- `scripts/source-text` support for archived CSV files (today a CSV falls through
  to the HTML parser, untested).
- FAQ page (owner writes it): how to read a page (footnotes, data years,
  ranges), what draft, stub and verified mean, planned markers.
- A source for *Limits to Growth: The 30-Year Update* itself (printed copy,
  `match = "manual"`), once the owner has a copy.
- Issue forms for corrections and source suggestions.
- A command that prints the canonical footnote line for a claim.
- Update `book.toml`'s site description to the narrowed scope (owner's wording).

## Parked

- Mass-flow models (`models/`), the `earthmania` Rust tool (`crates/`), the
  model year and rounding rules: `docs/parked/model-schema.md` and the full
  2026-11-27 decisions in `git show b9c50c1:EDITORIAL.md`.
- **Revisit after the first material page is verified** (owner, 2026-12-10).
  Data gathered in `data/sources/` until then is what flows would reuse. If
  models are unparked, start from the hybrid design proposed 2026-12-10: model
  files reference ledger claim IDs only (no numbers or sources of their own); a
  CLI exports committed Markdown fragments and static SVG Sankey diagrams,
  checked for freshness in CI; plain mdBook with `{{#include}}`, no
  preprocessor; interval closure with `residual`/`sorry` holes as in
  `docs/parked/model-schema.md`. Not taken from that proposal, as they break
  hard rules: a preprocessor, inline numbers and sources in flow files,
  tolerance-based balance checks, a fixed chapter template.

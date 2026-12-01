# Backlog

Status and open work. One line per item; rewrite in place, history lives in git.
Policy and decisions: `EDITORIAL.md`. Rules for AI sessions: `CLAUDE.md`.
Only the owner marks an item done.

## State (2026-12-01)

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
- **Drafts:** `src/materials/pet.md` is a skeleton of open research questions.
- **PET Switzerland dossier parked** (2026-12-01): too narrow for the PET page.
  Its sources (BAFU, PET-Recycling Schweiz) stay a possible regional example.

## Next steps (in order; each is shown to the owner before the next)

1. **Task 1: PET, a global overview** (`src/materials/pet.md`, owner, from
   2026-12-01). One page on PET worldwide: what it is, how and where it is made,
   where it goes after use, and where recycling hits its limits. Global by
   default; regions only where they differ a lot. Published **section by
   section**, one pull request each, in this order:
   1. *What PET is:* chemistry, structure, properties (few numbers).
   2. *How and where it is made:* feedstocks, process steps, global production
      by region and by product (bottles, fibre, film).
   3. *Where it goes:* global waste streams: collection, recycling (back into
      bottles, into fibre), incineration, landfill, leakage.
   4. *Bottlenecks:* degradation in reprocessing, contaminants, food-contact
      approval, where chemical recycling stands.

   Per section: research agent on that section's questions in the skeleton →
   owner accepts claims into `data/` → owner writes → one fact-checker run →
   verified → into `SUMMARY.md`. **Speed over completeness:** a handful of
   sources per section, one strong global source rather than many, and "no
   reliable global figure found" rather than a long hunt. Global PET figures
   often come only from industry (tier C): use them, name the interest.
   Starting sources: `docs/pet-sources.md`.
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

## Ideas, not scheduled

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

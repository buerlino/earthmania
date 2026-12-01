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
- **PET dossier (Switzerland, 2024)** returned on 2026-11-27 (placed on market,
  separately collected, recycling rate); not checked by the owner and not in
  the repo. BAFU prints the 2024 PET rate as "> 84" in its table and "85" in its
  note: two claims linked by `alternatives`; owner to ask BAFU which is meant.

## Next steps (in order; each is shown to the owner before the next)

1. **First statistics section.** The owner picks a page and section (candidate:
   PET in Switzerland, or global plastic waste by fate from the OECD's own
   Global Plastics Outlook data; `plastic_fate.py` reads OWID's processed copy,
   which is only a lead to it). The research agent returns proposed ledger entries; the
   owner checks them into `data/`.
2. **Notebook prints claims.** For a dataset source: the notebook records the
   file's `sha256` and prints, for each claim it backs, the claim ID and value.
   Code change with the three checks (`EDITORIAL.md`, Tooling and checks).
3. **Footnote check in CI.** A script, with a test that fails first: every
   `[^c-…]` exists in the ledger and is not retired; CI fails on mdBook's unused
   footnote warning. Runs on pull requests.
4. **Owner writes the section**, then one fact-checker run, owner verifies,
   page goes into `SUMMARY.md`.
5. **Further checks only as pages need them**, each with a failing test first:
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

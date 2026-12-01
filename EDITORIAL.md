# Earthmania Editorial Policy

The working agreement: what Earthmania is for, how content is produced, and the
rules every page meets. This file states the rules **in force**; the decision
log at the end records when each one changed, and git keeps the earlier
wording. Change a rule deliberately: edit it here and add a log line in the
same change.

How to write a page: `_guidelines.md`. Ledger format: `docs/sources-and-claims.md`.
Rules for AI sessions: `CLAUDE.md`. Current state and next steps: `docs/backlog.md`.

## Main goal

**Build a small, solid, trustworthy knowledge base — not a big one fast.**

Earthmania explains materials and industrial processes and gives their
statistics: what a thing physically is, what it turns into, where it goes,
where the real technical limits sit, and what the numbers say, each number
traceable to its primary source. Accuracy and trust come before coverage and
speed. Five excellent, fully verified pages are worth more than a hundred
plausible drafts.

Earthmania is part of a wider ecosystem of open knowledge, not a competitor to it.
Where others do something well (e.g. Our World in Data for data and charts),
we link to them and build on them.

**Parked (2026-12-01):** quantitative mass-flow models (`models/`, a Rust tool
in `crates/`) and the aim of a global systems map. Their draft design is kept
in `docs/parked/`; no rule below depends on it. Taking them up again is a new
decision.

## Principles

1. **Verified or not published.** Only content a human has verified against its
   sources appears on earthmania.org.
2. **Every claim is traceable** to a source that someone opened and recorded in the ledger.
3. **Every number carries context:** region, year, definition, source.
4. **Honest about uncertainty.** Contested figures are shown as ranges with an
   explanation of why sources differ. Unknowns are stated.
5. **Plain and simple.** Stock mdBook and plain Markdown: no custom theme, plugins
   or scripts. The one exception is embedded Our World in Data charts.

## Roles

- **The owner writes every page** and chooses what to cover. The owner checks
  every claim against its source before it enters the ledger, verifies each
  page, and gives the yes for each commit and merge.
- **AI is a research assistant, fact-checker and programmer.** A research agent
  proposes ledger entries, never prose (`.claude/agents/research.md`). A fresh,
  read-only fact-checker session advises on each pull request that changes a page
  (`.claude/agents/factcheck.md`). AI writes code: `scripts/`, `lab/`
  notebooks, CI.
- AI never supplies facts, numbers, quotes, dates or citations from memory, and
  no agent runs unattended.
- Anyone can report errors or suggest sources through GitHub issues. Earthmania
  has one author for now.

## Page status

Every page has exactly one status, recorded in its first line
(`<!-- status: … -->`, see `_guidelines.md`):

| Status | Meaning | On the site? |
|---|---|---|
| `draft` | Work in progress | No (not in `SUMMARY.md`) |
| `stub` | A short definition with no numbers, verified | Yes, marked as a stub |
| `verified` | Every claim checked by a human against its source | Yes |

A page may be published section by section: unverified sections are left out of
the page until verified. Verification is recorded in the page's status line
(date, by whom, PR number) and in the pull-request text, never in the ledger.

## Claims and footnotes

- **Every sentence containing a digit** (years included) carries a claim
  footnote in that sentence, and **every paragraph of prose carries at least
  one**. Names containing digits (CO2, PM2.5, nylon 6,6, standard numbers) are
  exempt. `src/intro.md` is exempt from the paragraph rule: it describes the
  project, not the world; its sentences with digits and its factual references
  are still cited.
- **Footnotes are hand-written** `[^c-<claim-id>]`, pointing at a claim in the
  ledger (`data/`). No preprocessor.
- Vague quantifiers ("most", "rarely") need a source; the fact-checker looks for them.
- **Numbers on pages use one house style (ISO):** decimal point; numbers of five
  or more digits grouped in threes with a no-break space (`40&nbsp;792`); never
  a comma or point as a grouping mark; years and numbers of four digits or
  fewer ungrouped. A page shows a claim's value exactly; a rounded figure is
  its own `derived` claim in the same source file (see `docs/sources-and-claims.md`).
- Data year next to every number, no more precision than the source, ranges stay
  ranges, and disagreements between good sources are shown on the page.

## The ledger

- **One file per source** in `data/sources/`, holding the source and every claim
  taken from it. Format and ID rules: `docs/sources-and-claims.md`.
- **Only what the source says.** A one-sided value ("> 84") is stored as
  printed, never closed with a number the source did not print. A figure given
  without a year is `"undated"`, never given a year. A `derived` claim records
  our own computation on that source's values, with its method and inputs.
- **IDs are permanent.** A wrong claim is retired and replaced, never renamed,
  moved, reused or deleted.
- **Three ways to back a number:**
  - **Quoted:** an exact quote of at most 300 characters, copied unchanged from
    `scripts/source-text`, plus its location. For reports, pages and papers.
  - **From a dataset:** a whole dataset (a statistics table, a CSV) published
    by its producer is one source (an aggregator's copy is a lead, not the
    source); a claim names the column, row and year it reads, and a `lab/`
    notebook reads it from the recorded file. This is the default for
    statistics.
  - **Derived:** a figure computed from claims of one source (a share, a sum, a
    rounding), with its method, its inputs and, unless it only rounds one
    claim, the notebook that computes it.
- **Source text is fetched at check time** from the archived copy (PDFs via
  pdftotext); no source text is stored in the repo. Where no usable text exists
  (paywall, scan), a quoted claim is marked `match = "manual"` with a reason.
- **Stable pointers.** Every web source has a Wayback snapshot with the full
  14-digit timestamp, copied from an existing snapshot, never built by hand. A
  dataset that cannot be archived is pinned by its SHA-256 hash and retrieval
  date. A printed book without an open full text is cited by ISBN, edition and
  page and checked by hand against the copy.
- A network failure makes a check inconclusive, never a pass.

## Sources

### Source tiers

| Tier | Kind | Use |
|---|---|---|
| A | Official statistics, primary datasets, peer-reviewed research and reviews, critically reviewed LCAs | Preferred |
| B | Government agencies and intergovernmental bodies | Preferred |
| C | Industry associations, advocacy NGOs, companies | Allowed, interest always named in text, never sole support for a contested claim |
| D | News, Wikipedia, blogs, aggregators' own text | Leads only: credited as the route ("via …") in the footnote, never as the source of a number |

### Rules

- Never cite a source that was not opened. Never cite from memory (human or AI).
- Cite the primary producer of data; credit an aggregator as the route. For
  data Our World in Data compiled, cite the original producer and credit OWID
  as the route. OWID's own text is not adapted.
- **Geography:** global by default, with regional breakouts (EU, US, others)
  where figures differ meaningfully.
- Restate facts in your own words.
- When a source is wrong and a better one shows it, correct the page and report
  the error upstream.

## Licensing

- Earthmania's licences are set out in `LICENSE`.
- Facts and numbers may be restated in our own words with a citation.
- Copied or adapted text, images, charts or data only from **CC0, public domain,
  CC BY or CC BY-SA** sources, credited in TASL format (Title, Author, Source,
  Licence — the *original's* licence, as stated on its own page). Never from NC,
  ND or all-rights-reserved material, and no quotations from them on a page.
- Charts are **redrawn from the underlying data** as static SVG, not copied as
  images. OWID charts may be embedded (iframe) with attribution where the
  chart's own page states a licence that allows it.

## Framing

- Mechanics, bottlenecks and numbers; no preaching. No "X is bad, use Y", no
  alternatives tables, no advice lists.
- Free-form pages, no fixed headings; folders by kind of node (`_guidelines.md`).
- Verified mini-stubs (a short definition with no numbers) may be published as
  `stub`. Links to unpublished pages are plain text with a planned marker.

## Tooling and checks

- **Plain mdBook.** Checks run in GitHub Actions and never change the site.
- **Checks are added when a page needs them**, each with a test seen to fail
  first. The first is the footnote check: CI fails on a `[^c-…]` reference that
  is undefined or not in the ledger, and on mdBook's warning for an unused
  footnote definition (mdBook renders a mistyped footnote as plain text without
  a warning). Candidates for later: ledger schema and IDs, quote match, house
  number style, internal links, freshness.
- **Code changes:** one concern per change, with three checks: a test seen to
  fail before the change, a review by a fresh session (not the one that wrote
  it), and one run against real data before the code is relied on.
- **`lab/`** holds Python notebooks for exploring data and drawing charts
  (`docs/data-analysis.md`). Downloads are not committed.
- Workflow oddities are logged in `docs/oddities.md` the day they happen.
- `docs/pollination/` (the N62 handover kit) is local reference only, never committed.

## Workflow

1. **Pick a page** (or one section of it). One pull request per page is the norm.
2. **Research.** The research agent returns proposed ledger entries, one block
   per source file, with licences as seen, archive links or hashes, and where
   sources disagree. For dataset sources, a `lab/` notebook reads the file.
3. **Ledger first.** Check the proposed entries against their sources; add the
   ones you accept.
4. **Write** the page by hand following `_guidelines.md`. Every footnote uses a
   claim ID from the ledger.
5. **Check.** Open a pull request; the checks must pass. Start one fresh
   fact-checker session per pull request that adds or changes claims or prose
   on a page, before it is marked or kept `verified`; it replies APPROVED or
   FIX. It advises; you decide.
6. **Verify.** Open each source (or re-run its notebook) and check each claim
   yourself. Update the status line and list what you checked in the pull request.
7. **Publish.** Add the page to `SUMMARY.md` if it is new, then merge.
8. **Maintain.** Corrections are made openly, never silently.

## Decision log

One line per decision; the rule itself lives in the sections above.

| Date | Decision |
|---|---|
| 2026-11-26 | Owner writes every page; AI researches and fact-checks only, never from memory, never unattended. |
| 2026-11-26 | Page statuses `draft` / `stub` / `verified`; verification recorded in status lines and PR text. |
| 2026-11-26 | Footnote on every sentence with a digit and every paragraph; hand-written footnotes. |
| 2026-11-26 | Free-form pages, no preaching; source tiers A–D; interested parties allowed and labelled; global by default. |
| 2026-11-26 | OWID: cite the original producer, credit OWID as route; embeds allowed where licensed. |
| 2026-11-26 | Plain mdBook; checks in Actions never change the site; solo author, open for issues. |
| 2026-11-27 | Ledger: one TOML file per source, permanent lowercase IDs, retire-and-replace. |
| 2026-11-27 | Quotes ≤ 300 characters from `scripts/source-text`; full 14-digit Wayback timestamps, copied not built. |
| 2026-11-27 | Undated figures stay `"undated"`; one-sided values stored as printed with `bound`. |
| 2026-11-27 | Printed books without open text: ISBN, edition, page, checked by hand. |
| 2026-11-27 | AI also writes code, one concern per change with three checks; oddities logged the same day. |
| 2026-11-27 | House number style (ISO); `src/intro.md` exempt from the paragraph rule. |
| 2026-11-27 | Declarative mass-flow models and a Rust model tool planned (parked 2026-12-01). |
| 2026-12-01 | **Scope narrowed to information and statistics.** Models, the Rust tool and the global systems map are parked in `docs/parked/`. |
| 2026-12-01 | **Dataset sources:** a whole dataset is one source; claims read from it, or derived from it, are checked by re-running a `lab/` notebook. A dataset may be pinned by SHA-256 when it cannot be archived. |
| 2026-12-01 | **Lighter ledger:** dropped `printed`, `decimal_mark` and `group_mark`; `licence_archive` required only when material is copied or adapted. |
| 2026-12-01 | **Lighter process:** one pull request per page; one fact-checker run per pull request (not per section); checks added when a page needs them, footnote check first. |
| 2026-12-01 | `lab/` (uv, marimo, polars, Altair) lives in the repo; charts are static SVG redrawn from ledger data. |

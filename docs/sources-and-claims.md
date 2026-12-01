<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
# Sources and claims ledger

Specification for Earthmania's provenance ledger in `data/`. Every number,
date, quote or checkable fact on a page is one claim here. This is the only
document that describes the ledger's file layout; other documents refer to
"the ledger (`data/`)".

Binding editorial rules: [`EDITORIAL.md`](../EDITORIAL.md). Writing rules:
[`_guidelines.md`](../_guidelines.md). Notebooks that read datasets:
[`docs/data-analysis.md`](data-analysis.md).

## Core rules

1. **One ledger for everything.** Every claim belongs to exactly one source.
2. **Never from memory.** Every entry comes from a source opened in the same
   session. Unsourced claims never merge.
3. **Only what the source says.** The ledger records source-stated facts, values
   and uncertainties only. A one-sided value ("> 84") is stored as printed, with
   `bound`, never closed with a number the source did not print. A figure the
   source gives without a year is recorded as `"undated"`, never given a year.
   The one exception is a `derived` claim, which records our own computation
   (`method`) on values from the same source and names its inputs (`from`).
4. **Verification does not live in the ledger.** No file has a `verified` or
   `status` field. Human verification is recorded in each page's status line
   and pull-request text, and by the fact-checker's `APPROVED` reply listing
   the checked claim IDs.
5. **Honest precision.** Values are stored as **normalised decimal strings**
   (preserving significant figures, without thousands separators or decimal
   commas). Ranges stay ranges.
6. **Disagreements stay visible.** Never hide conflicting sources in one claim.
   Record one claim per source value and link them, in both directions, with
   `alternatives`.
7. **IDs are permanent.** Once merged, a source ID or claim ID is never renamed,
   reused or deleted. A wrong claim is retired and, where needed, replaced by a
   new claim with a new ID (see **Retiring a claim**).

---

## Layout

```text
data/
  sources/
    <source-id>.toml    one file per source: the source and every claim taken from it
```

- **One file per primary source.** The file name without `.toml` is the source
  ID; the file holds no separate `id` key, so the two cannot disagree.
- **Contents, in this order:** `schema_version`, one `[source]` table, then zero
  or more `[claims.<claim-id>]` tables. Nothing else.
- **A claim belongs to the source of its file.** Claims have no `source` field.
- **A new edition is a new source.** Next year's statistic, a revised report or
  a changed dataset download gets its own file; it may name the edition it
  follows with `supersedes`. The older file stays as it is.
- **Claims are never moved between files.** A claim found to belong to a
  different source is retired, and a new claim with a new ID is added to the
  right file.
- **References use IDs, never paths.** Pages refer to sources and claims by ID
  only, so files can later move into subfolders at no cost.

## IDs

All IDs are lowercase. This is enforced, not a style choice: mdBook matches a
footnote reference to its definition by exact text, so a case difference
silently breaks the footnote.

**Source ID** (= file name):

- Pattern `^[a-z][a-z0-9]*(-[a-z0-9]+)*$`, at most 32 characters.
- Form `<organisation>-<short-title>-<edition>`; the edition is mandatory. The
  short title is in the source's own language, transliterated to ASCII
  (`ä`→`ae`, `ö`→`oe`, `ü`→`ue`, `ß`→`ss`, other accents dropped), so it
  matches the document when you open it.
- The last part is the edition: the year printed in the title; for a law, the
  year of the consolidated version; for a dataset, the year of the release or
  download; otherwise the `published` year. If two editions would still get
  the same ID, the month is added (`-2022-12`).
- Examples: `bafu-getraenkeverpackungen-2024`, `prs-geschaeftsbericht-2024`,
  `fedlex-vgv-2022`, `oecd-gpo-waste-fate-2023`.

**Claim ID**:

- Form `<source-id>--<what>`: the file's source ID, a double hyphen, then
  `<what>`. The prefix must equal the file name.
- `<what>` follows the source-ID pattern, at most 32 characters, as
  `<slug>[-<year>][-r<n>]`:
  - `<slug>` says briefly what is measured or stated (`pet-recycled-mass`).
  - `<year>` is required when the claim's `data_year` is a single year, and
    must equal it (`2024`). A claim whose `data_year` is a period, `"undated"`
    or absent has no year suffix, and its `<slug>` may not end in a four-digit
    part (write `iso9001`, not `iso-9001`).
  - `-r<n>` (`n` ≥ 2) marks a replacement that states the same thing as a
    retired claim: it is allowed only when the same ID without it (or with the
    previous `n`) exists in the same file and is retired. No other `<what>` may
    end in a part of the form `r` plus digits (write `r32-refrigerant`, not
    `refrigerant-r32`). A replacement that states something different (for
    example, the year was wrong) gets a fresh `<what>` instead. Either way, the
    retired claim names it in `replaced_by`.
- Examples: `bafu-getraenkeverpackungen-2024--pet-recycled-mass-2024`,
  `prs-geschaeftsbericht-2025--rate-eu-method-2024`,
  `prs-geschaeftsbericht-2025--rate-eu-method-2024-r2`,
  `fedlex-vgv-2022--art8-rate-definition`.

The double hyphen appears only as the separator. The prefix makes a claim ID
unique whenever file names are, shows which file holds it, and keeps two
editions that restate the same year apart.

---

## The `[source]` table

### Four kinds of source

| Kind | Required identifiers | Claims |
|---|---|---|
| Web page, report or paper | `url`, `archive` (papers also `doi` where one exists) | `quoted`, `match = "auto"` unless no text can be extracted |
| Dataset (a downloadable table: CSV, spreadsheet, API extract) | `dataset = true`, `url` (the exact download URL), and `archive` or `sha256` | `dataset` and `derived` |
| Printed book with an openly available full text | `isbn`, `edition`, `url`, `archive` (of the open text) | as for web sources |
| Printed book with no openly available full text | `isbn`, `edition`; no `url` or `archive` | all `match = "manual"`, quote transcribed by a person from the copy |

An open full text that exists but has no snapshot yet is archived first; it
never makes a book a source without a web copy.

A book with no open full text can be cited for its title, year and contents
through its library catalogue record, which is a web source (first row). Worked
example: `data/sources/loc-lccn-2004000125-2016.toml`, cited in `src/intro.md`.

**Datasets.**

- **The producer's own file.** A dataset source is the file the producer
  publishes (`url` = the producer's download, e.g. the OECD Data Explorer). An
  aggregator's processed file (an OWID grapher CSV) is a lead only, credited
  with `via`. It may be the source only when the producer publishes no file:
  then `author` is the producer, `notes` names the aggregator's processing, and
  the owner approves it explicitly.
- **Its documentation is its own source.** A metadata page or methodology PDF
  is a web source in its own file, cited with `quoted` claims.
- **Pinning.** Prefer a Wayback snapshot of the download URL. When the file
  cannot be archived (the host blocks it, or it is generated on request),
  record `sha256` of the file as downloaded and `accessed` as the download
  date; the notebook that reads it checks the hash. Whether archived or
  hashed, a re-download that differs is a new edition: a new source file.

### Fields

| Field | Type | Required | Rule |
|---|---|---|---|
| `title` | string | yes | Exact title as shown on the source (T in TASL). For a dataset, the producer's dataset title. |
| `author` | string or array of strings | yes | Person or organisation that produced the source (A in TASL). |
| `publisher` | string | no | Publishing organisation if distinct from `author`. |
| `tier` | `"A" \| "B" \| "C" \| "D"` | yes | Source tier per `EDITORIAL.md`. A tier `"D"` source cannot hold a quantitative claim; credit aggregators via `via`. |
| `interest` | string | if `tier = "C"` | Names the commercial, industry or advocacy interest (e.g. `"industry-association"`, `"advocacy-ngo"`). |
| `dataset` | boolean | for datasets | `true` marks a dataset source (see **Four kinds of source**). |
| `url` | string | see **Four kinds of source** | Direct URL of the primary source (S in TASL). For a dataset, the exact URL the file was downloaded from. |
| `archive` | string | see **Four kinds of source** | Wayback Machine snapshot URL with the full 14-digit timestamp (`https://web.archive.org/web/<YYYYMMDDhhmmss>/<url>`), copied from a snapshot that exists, never built by hand. `scripts/source-text` rejects shorter timestamps and fails if Wayback redirects to another capture. |
| `sha256` | string | for a dataset without `archive` | Lowercase hex SHA-256 of the downloaded file, as computed by the notebook that reads it. |
| `isbn` | string | for printed books | ISBN as printed in the copy consulted. It identifies one edition in one format. |
| `edition` | string | with `isbn` | Edition as printed in the copy consulted (e.g. `"2nd edition"`). |
| `doi` | string | for papers and datasets, where one exists | A persistent name, not a copy of the text: it never replaces `archive` or `sha256`. |
| `published` | string | yes | Publication or dataset release date (`"YYYY-MM-DD"` or `"YYYY"`), or `"unknown"`. |
| `accessed` | string | yes | ISO date (`"YYYY-MM-DD"`) when the source was opened or downloaded. |
| `licence` | string | yes | Licence stated on the source itself (L in TASL), e.g. `"CC-BY-4.0"`, `"CC0-1.0"`, `"public-domain"`, `"all-rights-reserved"`. `"none-stated"` when the source states no licence at all (e.g. a library catalogue record); treated like `"all-rights-reserved"`, so `use = "cite"`. |
| `licence_seen_at` | string | yes | Exact URL where that licence statement was seen; for a book without `archive`, the place in the copy (e.g. `"copyright page"`). |
| `licence_archive` | string | if `use` is `"adapted"` or `"copied"` | Wayback snapshot of the `licence_seen_at` page, full 14-digit timestamp, copied from an existing snapshot. Recommended for every source. Several sources may share one. |
| `use` | `"cite" \| "adapted" \| "copied"` | yes | `"adapted"` and `"copied"` are allowed **only** for `CC0`, `public-domain`, `CC-BY` or `CC-BY-SA`. NC, ND and `all-rights-reserved` sources must use `"cite"`. A chart redrawn from a dataset counts as `"adapted"`. |
| `via` | string | no | URL (or source ID) of an aggregator or secondary route (e.g. Our World in Data, Wikipedia) used to locate the primary source. |
| `supersedes` | string | no | Source ID of the earlier edition this source follows. |
| `notes` | string | no | Brief provenance notes (language, errata, how the file was obtained). |

A merged `[source]` table may be corrected (for example a new `archive` after a
snapshot disappears); every claim in its file is then re-checked. A different
document or file is always a new source.

---

## Claim tables `[claims.<claim-id>]`

One table per checkable number or statement taken from the file's source.

### Four bases

| `basis` | Backed by | Checked by |
|---|---|---|
| `"quoted"` | `quote` + `locator` | `scripts/source-text` on the archive (or a person, for `match = "manual"`) |
| `"dataset"` | `locator` naming the cell(s) in a dataset source | re-running `notebook`, which reads the pinned file and prints the value |
| `"derived"` | `method` + `from` (input claims in the same file); `notebook` unless `method` is the rounding of one claim | re-running `notebook`, or redoing the rounding by hand |
| `"estimate"` | `by` + `note` + `locator`, a range or value the source gives as an estimate | a person, against `locator` |

A page shows a claim's value exactly as stored. To show a rounded figure,
record it as a `derived` claim in the same file whose `method` says how it was
rounded and whose `from` names the claim it rounds. This works for any source,
quoted or dataset.

**Checking a `series`.** A series has no single value. Its notebook prints the
claim ID, the number of rows plotted and a SHA-256 of the plotted table
(columns as named in `locator`, rows filtered and sorted), and writes the SVG.
The claim stores the row count and hash (`rows`, `table_sha256`); the
fact-checker re-runs the notebook and compares. A series computed from the data (shares, sums) has `basis =
"derived"` with `method`.

### Fields

| Field | Type | Required | Rule |
|---|---|---|---|
| `basis` | `"quoted" \| "dataset" \| "derived" \| "estimate"` | yes | See **Four bases**. `"dataset"` only in a dataset source; `"derived"` in any source. `"unsourced"` never merges. |
| `kind` | `"quantity" \| "statement" \| "series"` | yes | `"quantity"` for one number; `"statement"` for a qualitative claim; `"series"` for a set of values drawn as a chart (columns, regions, years), with no `value`. |
| `value` | string | if `kind = "quantity"` and no `range` | **Normalised decimal string** (ASCII digits, optional `.` decimal point, optional leading `-`, no thousands separators or decimal commas), preserving the source's significant figures. |
| `bound` | `"lower" \| "upper"` | see rule | Set when the source prints **this claim's own value** as a one-sided limit ("> 84 Prozent" for the rate itself). Only with `value`; never with `range` or `uncertainty`. A limit that is part of what the claim states — a legal minimum, a target — is a point value without `bound`. A person sets `bound` and the fact-checker confirms it. `>` and `≥` are not distinguished. |
| `range` | `[string, string]` | if the source gives a range | Lower and upper bounds as normalised decimal strings (`["lo", "hi"]`). |
| `unit` | string | if `kind` is `"quantity"` or `"series"` | Unit as measured (`"t"`, `"kt"`, `"%"`, `"kg/person"`, …). |
| `uncertainty` | inline table | no | **Source-stated** uncertainty only (`{ rel = "<decimal>" }`, `{ abs = "<decimal>" }`, or `{ range = ["lo", "hi"] }`). Omit when the source states none. |
| `region` | string | if `kind` is `"quantity"` or `"series"` | Geographic scope (`"CH"`, `"EU-27"`, `"global"`, etc.). A series covering several regions lists them comma-separated (`"CH, DE, FR"`). |
| `data_year` | string | if `kind` is `"quantity"` or `"series"` | Calendar year or period the data describes (`"YYYY"` or `"YYYY-YYYY"`), or `"undated"` when the source gives the figure without a year. An `"undated"` claim says so in `scope` and may be cited without implying a year. |
| `scope` | string | yes | Exact definition of what is measured or stated. |
| `locator` | string | yes | Exact location: page number, section heading, table or figure; for a dataset, the column(s) and the row filter (e.g. `"column value_recycled; entity = World; year = 2019"`). |
| `quote` | string | if `basis = "quoted"` | Exact short span copied unchanged from the output of `scripts/source-text` (see **Quote text**), **maximum 300 characters**, containing the number if the claim has one. For `match = "manual"`, the text a person transcribed from the source. Kept strictly for verification (covered by the `LICENSE` Section 3 exception). |
| `match` | `"auto" \| "manual"` | no (defaults to `"auto"`) | For quoted claims. `"manual"` only when no usable text can be extracted (paywall, scan, chart-only, printed book). |
| `match_reason` | string | if `match = "manual"` | Concrete reason automatic quote matching cannot run. |
| `notebook` | string | if `basis = "dataset"`; for `"derived"` unless it only rounds one claim | Path of the `lab/` notebook that reads the dataset and prints this claim's value (see `docs/data-analysis.md`). |
| `rows`, `table_sha256` | integer, string | if `kind = "series"` | Row count and lowercase hex SHA-256 of the plotted table, as printed by `notebook`. Updated when the notebook's output changes for the same data (a different file is a new source). |
| `from` | array of strings | if `basis = "derived"` | Claim IDs in the same file that the value is computed from; for a whole-dataset computation, the `dataset` claims or `series` it uses. |
| `method` | string | if `basis = "derived"` | One line saying how the value is computed from its inputs (e.g. `"sum of the four fate columns, World, 2019, rounded to 3 significant figures"`). |
| `by` | string | if `basis = "estimate"` | Who produced the estimate (source ID or explicit attribution). |
| `note` | string | if `basis = "estimate"` | Basis and caveats of the estimate. |
| `alternatives` | array of strings | no | Claim IDs from other sources (or another place in the same source) that give a different value for the same quantity. Listed in **both** directions. |
| `disagreement_note` | string | if `alternatives` is non-empty | Brief explanation of why the values differ (scope, year, method, definition). |
| `retired` | string | no | Reason the claim must no longer be cited. See **Retiring a claim**. |
| `replaced_by` | string | only with `retired` | Claim ID of the claim that replaces it. |

### Retiring a claim

A merged claim is never renamed, moved or deleted, and its **frozen fields**
never change in place: `basis`, `kind`, `value`, `range`, `bound`, `unit`,
`uncertainty`, `region`, `data_year`, `scope`, `quote`, `method`, `from`, `by`, `note`.
Only `locator`, `match`, `match_reason`, `notebook`, `rows`, `table_sha256`, `alternatives`,
`disagreement_note`, `retired` and `replaced_by` may be edited.

When a claim turns out to be wrong, or to belong to another source, it gets
`retired = "<reason>"` (and `replaced_by` when a new claim takes its place) and
stays in its file, so its ID is never reused. Pages may not cite a retired claim.

A pull request that edits or retires a merged claim lists every page citing
it; those pages are re-verified, because they were checked against the old
content.

### Quote text

A `quote` is compared against what `scripts/source-text` prints, so both sides
use one normalisation, defined in that script (`normalise_text`):

- Unicode NFC. Not NFKC, which would turn `m²` into `m2`.
- No-break and typographic spaces become a plain space; soft hyphens and
  zero-width characters are removed.
- Runs of spaces and tabs collapse to one space; lines are trimmed and blank
  lines dropped.
- When matching, a line break counts as one space, so a quote that runs across
  a line break in the extracted text is written with a single space there.
- Everything else is kept as printed, including the source's digit grouping,
  decimal comma and typographic apostrophes.

Copy a quote from the script's output, never from a browser, a PDF viewer or
`WebFetch`. When a number comes from a PDF table, check its row on the rendered
page before proposing the claim: the extracted text can run neighbouring rows
together (`docs/oddities.md`, 2026-11-27).

---

## Template: `data/sources/<source-id>.toml`

`schema_version = "0.2"` (2026-12-01) dropped `printed`, `decimal_mark` and
`group_mark` and added datasets. Files written as `"0.1"` stay valid: no merged
file used the dropped fields.

### Web page, report or paper

```toml
schema_version = "0.2"

[source]
title = "{{title as shown on the source}}"
author = "{{person or organisation}}"
# publisher = "{{publisher, if different}}"
tier = "B" # "A" | "B" | "C" | "D"
# interest = "{{required if tier = 'C'}}"
url = "https://example.org/{{primary-source-path}}"
archive = "https://web.archive.org/web/{{14-digit timestamp}}/https://example.org/{{primary-source-path}}"
# doi = "{{doi}}"               # papers
# isbn = "{{as printed}}"       # printed books
# edition = "{{as printed}}"    # with isbn
published = "{{YYYY-MM-DD or YYYY or unknown}}"
accessed = "{{YYYY-MM-DD}}"
licence = "{{exact licence as seen on the source}}"
licence_seen_at = "https://example.org/{{page-stating-licence}}"
# licence_archive = "https://web.archive.org/web/{{14-digit timestamp}}/https://example.org/{{page-stating-licence}}"
use = "cite" # "cite" | "adapted" | "copied"
# via = "https://ourworldindata.org/{{optional-route}}"

# Quoted number
[claims.example-report-2024--what-is-measured-2024]
basis = "quoted"
kind = "quantity"
value = "{{normalised decimal string, e.g. 12300 or 4.5}}"
# bound = "lower" # only if the source prints this value as a one-sided limit ("> 84")
unit = "{{unit}}"
region = "{{region}}"
data_year = "2024" # or "undated"
scope = "{{exact definition of what is measured}}"
locator = "{{page, section, table or chart}}"
quote = "{{exact span from scripts/source-text output, max 300 characters}}"

# Quoted statement (region and data_year optional)
[claims.example-report-2024--what-is-stated]
basis = "quoted"
kind = "statement"
scope = "{{what the statement applies to}}"
locator = "{{page or section}}"
quote = "{{exact span from scripts/source-text output, max 300 characters}}"
```

### Dataset

```toml
schema_version = "0.2"

[source]
title = "{{producer's dataset title}}"
author = "{{producer}}"
tier = "A"
dataset = true
url = "{{the producer's exact download URL, not an aggregator's}}"
# archive = "https://web.archive.org/web/{{14-digit timestamp}}/{{download URL}}"
sha256 = "{{hex digest printed by the notebook}}" # when there is no archive
# doi = "{{dataset doi}}"
published = "{{release date or YYYY}}"
accessed = "{{download date}}"
licence = "{{licence as seen}}"
licence_seen_at = "{{URL}}"
use = "adapted" # a redrawn chart; "cite" if only numbers are restated
licence_archive = "https://web.archive.org/web/{{14-digit timestamp}}/{{licence page}}" # required with use = "adapted"
via = "https://ourworldindata.org/grapher/{{chart}}" # if found through an aggregator

# One cell
[claims.example-data-2023--recycled-mass-world-2019]
basis = "dataset"
kind = "quantity"
value = "{{cell value}}"
unit = "t"
region = "global"
data_year = "2019"
scope = "{{definition from the dataset's documentation}}"
locator = "{{column}}; {{row filter}}"
notebook = "lab/notebooks/{{notebook}}.py"

# A computed or rounded figure
[claims.example-data-2023--recycled-share-world-2019]
basis = "derived"
kind = "quantity"
value = "{{as shown on the page}}"
unit = "%"
region = "global"
data_year = "2019"
scope = "{{what the share is of}}"
locator = "{{columns}}; {{row filter}}"
method = "{{how it is computed and rounded}}"
from = ["example-data-2023--waste-by-fate-series"]
notebook = "lab/notebooks/{{notebook}}.py"

# A chart
[claims.example-data-2023--waste-by-fate-series]
basis = "dataset"
kind = "series"
unit = "t"
region = "{{regions shown}}"
data_year = "2000-2019"
scope = "{{what the chart shows}}"
locator = "{{columns}}; {{row filter}}"
notebook = "lab/notebooks/{{notebook}}.py"
rows = 0 # as printed by the notebook
table_sha256 = "{{as printed by the notebook}}"
```

---

## Using claims on pages

- Cite a claim with `[^c-<claim-id>]` per `_guidelines.md`. Every sentence
  containing a digit carries a claim footnote, and every paragraph carries at
  least one (`src/intro.md` is exempt from the paragraph rule). Footnote
  definitions are hand-written under `## Sources`.
- A chart cites its `series` claim in a footnote in its caption.

## Who checks what

- **Scripts** (added as pages need them, each with a test that fails first; see
  `EDITORIAL.md`, Tooling and checks):
  - **Footnotes (first):** every `[^c-<id>]` on a page exists in the ledger and
    is not retired; no unused footnote definitions.
  - **Later candidates:** layout and ID patterns; required fields per kind of
    source and basis; claim IDs unique across files; `alternatives` listed both
    ways; quote match on changed files (exit `3` from `scripts/source-text` is
    inconclusive, never a pass); notebook values equal ledger values; page
    numbers in house style equal their claim's value; permanence of merged
    claims against `main`; licence lint; wording overlap with NC, ND and
    all-rights-reserved sources.
- **Fact-checker (fresh, read-only session, once per pull request that adds or changes claims or prose on a page, before it is marked or kept `verified`):**
  overstatement, precision, scope, year, vague quantifiers, licence on the
  actual page, primary-source rule. Replies `APPROVED` with checked claim IDs
  (plus an `INCONCLUSIVE:` line for any it could not check because the network
  failed), or `FIX` with at most five findings.
- **Owner:** opens each source (or re-runs its notebook), verifies each claim
  personally (for printed books, against the copy), writes the prose, updates
  the page's status line, and merges.

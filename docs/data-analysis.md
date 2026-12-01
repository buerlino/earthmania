<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
# Data analysis: setup and web pages

Set up on 2026-12-01. How Earthmania uses Python notebooks to read datasets,
back dataset claims and redraw charts, and the web pages found useful so far.
Binding rules stay in `EDITORIAL.md` and `docs/sources-and-claims.md`; this
file changes none of them.

## Where analysis fits

- **Two uses.** Exploring: finding, comparing and understanding figures (leads
  only). Backing claims: a notebook named in a ledger claim's `notebook` field
  reads a dataset source's file and prints the claim's value, so the owner and
  the fact-checker can re-run it. A number reaches a page only as a ledger
  claim in `data/` (`basis = "dataset"` or `"derived"` for numbers read or
  computed here).
- **A notebook that backs claims** checks the file it reads against the
  source's `sha256` (or reads the archived copy) and prints one line per claim:
  its ID and value (for a `series`: its ID, row count and a hash of the
  plotted table). Planned in `docs/backlog.md`; `plastic_fate.py` does not do
  this yet.
- **Charts are redrawn from the underlying data** (`EDITORIAL.md`,
  Licensing), exported as static SVG, with alt text. Plain mdBook stays plain: no JavaScript charts.
  The only interactive charts are embedded OWID iframes, as `_guidelines.md`
  already allows.
- **Lists below are leads, not sources.** An entry here says a page exists and
  what it offers. It is not a ledger source and holds no claims.

## Setup

| Part | Choice | Notes |
|---|---|---|
| Python | uv-managed project, Python 3.12 (system) | uv 0.12.15 is installed; no global packages needed |
| Notebooks | marimo | Notebooks are plain `.py` files: readable diffs, no hidden state |
| Tables | polars (pandas where a library needs it) | |
| Charts | Altair + `vl-convert-python` for SVG export | Static SVG into `src/images/` |
| Data access | `owid-catalog`, `eurostat`, or plain CSV URLs | OWID: `grapher/<slug>.csv` and `.metadata.json` |
| Editor | VSCodium + marimo extension (Open VSX) | Python and Jupyter extensions are already installed |

Version pinning: `lab/pyproject.toml` sets `exclude-newer` (2026-11-17 at
setup), so uv only installs releases older than that date. Move it forward on
purpose, keeping it at least two weeks behind today, then run `uv lock --upgrade`.

```text
lab/
  pyproject.toml   uv.lock   committed
  notebooks/       marimo .py notebooks, committed
  .venv/           gitignored, rebuilt by `uv sync`
  raw/             downloads, dated per day, gitignored, re-fetchable
  out/             exported SVG before they are copied to src/images/, gitignored
```

### Use

```bash
cd lab
uv sync                                       # create or update .venv
uv run marimo edit notebooks/plastic_fate.py  # browser editor
uv run --frozen python notebooks/plastic_fate.py  # run as a plain script (smoke test)
uv add <package>                              # new dependency, respects exclude-newer
```

In VSCodium, open a notebook in `lab/notebooks/` with the marimo extension; the
interpreter is `lab/.venv` (local `.vscode/settings.json`, gitignored).

### Notebooks

| Notebook | What it does |
|---|---|
| `plastic_fate.py` | OWID `plastic-fate` CSV + metadata → long table → stacked area by region (tonnes or share) → SVG export button |

## Web pages

All checked as reachable on 2026-12-01.

### Data (leads)

| What | URL | Notes |
|---|---|---|
| OWID: plastic pollution topic | https://ourworldindata.org/plastic-pollution | Route only; cite the original producer |
| OWID: chart data API | https://docs.owid.io/projects/etl/api/chart-api/ | `grapher/<slug>.csv`, `.metadata.json`; some charts return 403 "non-redistributable" |
| OWID: plastic waste by disposal method (chart) | https://ourworldindata.org/grapher/plastic-fate | Metadata names OECD (2023) as the source |
| `owid-catalog` (PyPI) | https://pypi.org/project/owid-catalog/ | |
| Eurostat: packaging waste (`env_waspac`) | https://ec.europa.eu/eurostat/databrowser/view/env_waspac/default/table | API answered, last updated 2026-11-10 |
| `eurostat` (PyPI) | https://pypi.org/project/eurostat/ | Last release 2024; the REST API works without it |
| OECD Global Plastics Outlook (report) | https://www.oecd.org/en/publications/global-plastics-outlook_de747aef-en.html | Blocks scripted access (403); open in a browser |
| OECD Global Plastics Outlook database | https://doi.org/10.1787/c0821f81-en | Resolves to the OECD Data Explorer |
| UN Comtrade (trade in plastic waste) | https://comtradeplus.un.org/ | Redirects to `comtrade.un.org/en/` |
| opendata.swiss | https://opendata.swiss/en | Swiss open government data |
| BAFU: waste | https://www.bafu.admin.ch/en/waste | Old `/bafu/en/home/topics/waste.html` path redirects here |
| PET-Recycling Schweiz | https://petrecycling.ch/ | Industry body: tier C with `interest` |

### Tools and learning

| What | URL |
|---|---|
| marimo | https://marimo.io/ , docs https://docs.marimo.io/ |
| marimo VSCodium extension (Open VSX) | https://open-vsx.org/extension/marimo-team/vscode-marimo |
| uv | https://docs.astral.sh/uv/ |
| polars user guide | https://docs.pola.rs/ |
| Vega-Altair | https://altair-viz.github.io/ |
| *Python for Data Analysis* (McKinney, free online) | https://wesmckinney.com/book/ |

## Decisions (owner, 2026-12-01)

1. `lab/` lives inside this repo.
2. A chart on a page plots only ledger data: a `series` claim of one dataset
   source, footnoted in the chart's caption.
3. Downloads are not committed, only the code that fetches them; the ledger's
   archive snapshot or `sha256` is the permanent record of which file was used.

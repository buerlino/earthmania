import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")


@app.cell
def _():
    import json
    import urllib.request
    from datetime import date

    import altair as alt
    import marimo as mo
    import polars as pl

    return alt, date, json, mo, pl, urllib


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Plastic waste by disposal method

    First Earthmania lab notebook. It downloads one Our World in Data chart's
    data, reshapes it and redraws it as a static SVG.

    **Leads only.** Nothing here goes onto a page directly. A number used in
    prose becomes a ledger claim in `data/`, cited to the primary producer
    (the metadata below names it), with OWID credited as the route.
    """)
    return


@app.cell
def _(date, mo):
    # Paths are relative to this notebook, so it runs from any directory.
    LAB = mo.notebook_dir().parent
    RAW = LAB / "raw"
    OUT = LAB / "out"
    RAW.mkdir(exist_ok=True)
    OUT.mkdir(exist_ok=True)

    SLUG = "plastic-fate"
    BASE = f"https://ourworldindata.org/grapher/{SLUG}"
    TODAY = date.today().isoformat()
    return BASE, OUT, RAW, SLUG, TODAY


@app.cell
def _(BASE, RAW, SLUG, TODAY, urllib):
    # Download once per day; files are dated so you can see what you used.
    def fetch(url, path):
        if not path.exists():
            req = urllib.request.Request(url, headers={"User-Agent": "earthmania-lab"})
            with urllib.request.urlopen(req, timeout=60) as r:
                path.write_bytes(r.read())
        return path

    csv_path = fetch(f"{BASE}.csv?useColumnShortNames=true", RAW / f"{SLUG}-{TODAY}.csv")
    meta_path = fetch(f"{BASE}.metadata.json", RAW / f"{SLUG}-{TODAY}.metadata.json")
    return csv_path, meta_path


@app.cell
def _(json, meta_path, mo):
    # Who actually produced the data: this is what a ledger source would cite.
    meta = json.loads(meta_path.read_text())
    _rows = [
        {
            "column": name,
            "unit": col.get("unit"),
            "timespan": col.get("timespan"),
            "last updated": col.get("lastUpdated"),
            "citation": col.get("citationLong"),
        }
        for name, col in meta["columns"].items()
    ]
    mo.vstack([mo.md(f"**{meta['chart']['title']}**"), mo.ui.table(_rows, selection=None)])
    return (meta,)


@app.cell
def _(csv_path, pl):
    # Wide (one column per fate) to long (one row per region, year, fate):
    # the shape most chart libraries want.
    FATES = {
        "value_recycled": "Recycled",
        "value_incinerated": "Incinerated",
        "value_landfilled": "Landfilled",
        "littered_mismanaged_combined": "Mismanaged",
    }
    # Declare the value columns as floats: polars guesses types from the first
    # rows, and some later rows carry decimals.
    wide = pl.read_csv(csv_path, schema_overrides={c: pl.Float64 for c in FATES})
    long = (
        wide.unpivot(index=["entity", "year"], on=list(FATES), variable_name="fate", value_name="tonnes")
        .with_columns(pl.col("fate").replace_strict(FATES))
        .drop_nulls("tonnes")
    )
    long
    return FATES, long


@app.cell
def _(long, mo):
    region = mo.ui.dropdown(
        options=sorted(long["entity"].unique()), value="World", label="Region"
    )
    as_share = mo.ui.switch(label="Show as share of total")
    mo.hstack([region, as_share], justify="start")
    return as_share, region


@app.cell
def _(FATES, alt, as_share, long, meta, pl, region):
    _d = long.filter(pl.col("entity") == region.value).with_columns(
        (pl.col("tonnes") / pl.col("tonnes").sum().over("year")).alias("share")
    )
    _y = (
        alt.Y("share:Q", stack="normalize", title="Share of plastic waste", axis=alt.Axis(format="%"))
        if as_share.value
        else alt.Y("tonnes:Q", stack="zero", title="Plastic waste (tonnes)")
    )
    chart = (
        alt.Chart(_d)
        .mark_area()
        .encode(
            x=alt.X("year:O", title=None),
            y=_y,
            color=alt.Color("fate:N", sort=list(FATES.values()), title=None),
            order=alt.Order("fate_order:Q"),
            tooltip=["year", "fate", alt.Tooltip("tonnes:Q", format=",")],
        )
        .transform_calculate(fate_order=f"indexof({list(FATES.values())}, datum.fate)")
        .properties(
            title=alt.Title(
                f"Plastic waste by disposal method: {region.value}",
                subtitle=f"Data: {meta['columns']['Recycled']['citationShort']}",
            ),
            width=600,
            height=320,
        )
    )
    chart
    return (chart,)


@app.cell
def _(mo):
    export = mo.ui.run_button(label="Export SVG to lab/out/")
    export
    return (export,)


@app.cell
def _(OUT, SLUG, as_share, chart, export, mo, region):
    mo.stop(not export.value)
    _name = f"{SLUG}-{region.value.lower().replace(' ', '-')}{'-share' if as_share.value else ''}.svg"
    chart.save(OUT / _name)
    mo.md(f"Saved `lab/out/{_name}`. Copy it to `src/images/` only once its numbers are ledger claims.")
    return


if __name__ == "__main__":
    app.run()

"""Fetch annual patent series for Italy (Eurostat + OECD) and build tidy and wide outputs.

Sources
-------
* Eurostat ``pat_ep_tot`` (EPO Patent Index, by filing year, 2004 onwards):
  applications to the EPO by applicant's / inventor's country of residence.
* OECD ``DSD_PATENTS@DF_PATENTS`` (OECD.STI.PIE, Patents by technology):
  EPO, PCT (WIPO), triadic and IP5 families, by inventor's country and priority date,
  plus technology fields and OECD nowcasts.

Outputs
-------
* ``data/processed/italy_patent_series_2000_2025.csv``: tidy (one row per series-year).
* ``data/processed/italy_patent_series_wide.csv``: one row per series, years in columns,
  same layout as the project's annual R&D database (``series_id, gruppo, variabile, unita,
  fonte, codice_dataset, <years>``).

Observed values are copied as published. Derived rows (shares, patents per EUR bn of R&D)
are tagged ``derivato`` in ``fonte`` and their formula is given in ``codice_dataset``.
Missing values stay missing.
"""

from __future__ import annotations

import argparse
import io
import json
import urllib.request
from pathlib import Path

import pandas as pd

EUROSTAT_URL = (
    "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/pat_ep_tot"
    "?geo={geo}&format=JSON&lang=en"
)
OECD_URL = (
    "https://sdmx.oecd.org/public/rest/data/OECD.STI.PIE,DSD_PATENTS@DF_PATENTS,1.0/"
    ".A....ITA+EU27_2020+W......?startPeriod=2000"
)
GROUP = "Brevetti"

# (series_id, variabile, unita, filters on OECD columns)
OECD_SERIES: list[tuple[str, str, str, dict[str, str]]] = [
    ("OE_PAT_EPO_INVT_PRIO_NR", "Domande di brevetto all'EPO - inventori residenti in Italia, per anno di priorità",
     "numero (conteggi frazionari)", dict(PATENT_AUTHORITIES="6F0", MEASURE="AP", DATE_TYPE="PRIORITY", AGENT_ROLE="INVENTOR", OECD_TECHNOLOGY_PATENT="_Z", WIPO="_T")),
    ("OE_PAT_EPO_INVT_PRIO_NOWC", "Domande di brevetto all'EPO - inventori in Italia, per anno di priorità - nowcast OCSE",
     "numero (stima OCSE)", dict(PATENT_AUTHORITIES="6F0", MEASURE="AP", DATE_TYPE="PRIORITY", AGENT_ROLE="INVENTOR", OECD_TECHNOLOGY_PATENT="TOTAL_EST")),
    ("OE_PAT_PCT_INVT_PRIO_NR", "Domande PCT (WIPO) - inventori residenti in Italia, per anno di priorità",
     "numero (conteggi frazionari)", dict(PATENT_AUTHORITIES="9P50_1", MEASURE="AP", DATE_TYPE="PRIORITY", AGENT_ROLE="INVENTOR", OECD_TECHNOLOGY_PATENT="_Z", WIPO="_T")),
    ("OE_PAT_TRIAD_INVT_PRIO_NR", "Famiglie brevettuali triadiche (EPO, JPO, USPTO) - inventori in Italia, per anno di priorità",
     "numero di famiglie (conteggi frazionari)", dict(PATENT_AUTHORITIES="9P50_2", MEASURE="PF", DATE_TYPE="PRIORITY", AGENT_ROLE="INVENTOR", OECD_TECHNOLOGY_PATENT="_Z", WIPO="_T")),
    ("OE_PAT_TRIAD_INVT_PRIO_NOWC", "Famiglie brevettuali triadiche - inventori in Italia - nowcast OCSE",
     "numero di famiglie (stima OCSE)", dict(PATENT_AUTHORITIES="9P50_2", MEASURE="PF", DATE_TYPE="PRIORITY", AGENT_ROLE="INVENTOR", OECD_TECHNOLOGY_PATENT="TOTAL_EST")),
    ("OE_PAT_IP5_INVT_PRIO_NR", "Famiglie brevettuali IP5 - inventori in Italia, per anno di priorità",
     "numero di famiglie (conteggi frazionari)", dict(PATENT_AUTHORITIES="9P50_3", MEASURE="PF", DATE_TYPE="PRIORITY", AGENT_ROLE="INVENTOR", OECD_TECHNOLOGY_PATENT="_Z", WIPO="_T")),
    ("OE_PAT_USPTO_INVT_PRIO_NR", "Domande di brevetto all'USPTO - inventori in Italia, per anno di priorità",
     "numero (conteggi frazionari)", dict(PATENT_AUTHORITIES="US50", MEASURE="AP", DATE_TYPE="PRIORITY", AGENT_ROLE="INVENTOR", OECD_TECHNOLOGY_PATENT="_Z", WIPO="_T")),
    ("OE_PAT_EPO_GRANT_APPL_NR", "Brevetti concessi dall'EPO - titolari residenti in Italia, per anno di concessione",
     "numero (conteggi frazionari)", dict(PATENT_AUTHORITIES="6F0", MEASURE="GR", DATE_TYPE="GRANT", AGENT_ROLE="APPLICANT", OECD_TECHNOLOGY_PATENT="_Z", WIPO="_T")),
]
TECH = {
    "ICT": "ICT", "PHARMA": "farmaceutica", "BIOTECH": "biotecnologie",
    "MEDICAL": "tecnologie mediche", "AI": "intelligenza artificiale", "ENV_TECH": "tecnologie ambientali",
}
for code, label in TECH.items():
    OECD_SERIES.append((
        f"OE_PAT_EPO_{code}_APPL_NR",
        f"Domande di brevetto all'EPO - {label} - richiedenti in Italia, per anno di deposito",
        "numero (conteggi frazionari)",
        dict(PATENT_AUTHORITIES="6F0", MEASURE="AP", DATE_TYPE="APPLICATION", AGENT_ROLE="APPLICANT", OECD_TECHNOLOGY_PATENT=code, WIPO="_Z"),
    ))

OECD_CODE = "DSD_PATENTS@DF_PATENTS (OECD.STI.PIE)"
ES_CODE = "pat_ep_tot (sdg_09_40)"


def _get(url: str, accept: str | None = None) -> bytes:
    headers = {"User-Agent": "italy-rd-investment-shock/patent-fetch"}
    if accept:
        headers["Accept"] = accept
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=120) as resp:  # noqa: S310 - fixed official URLs
        return resp.read()


def eurostat_long(geo: str) -> pd.DataFrame:
    """Return Eurostat pat_ep_tot for one geo as a long frame (coop_ptn, unit, year, value)."""
    d = json.loads(_get(EUROSTAT_URL.format(geo=geo)))
    dims = d["id"]
    sizes = d["size"]
    cats = {k: sorted(v["category"]["index"], key=v["category"]["index"].get) for k, v in d["dimension"].items()}
    rows = []
    for flat, val in d["value"].items():
        idx, rem = {}, int(flat)
        for dim, size in zip(reversed(dims), reversed(sizes)):
            idx[dim] = cats[dim][rem % size]
            rem //= size
        rows.append({"coop_ptn": idx["coop_ptn"], "unit": idx["unit"], "geo": geo, "year": int(idx["time"]), "value": val})
    if not rows:
        raise RuntimeError(f"Eurostat pat_ep_tot returned no data for {geo}")
    return pd.DataFrame(rows)


def oecd_frame() -> pd.DataFrame:
    raw = _get(OECD_URL, "application/vnd.sdmx.data+csv; charset=utf-8")
    df = pd.read_csv(io.BytesIO(raw))
    expected = {"PATENT_AUTHORITIES", "MEASURE", "DATE_TYPE", "REF_AREA", "AGENT_ROLE", "WIPO",
                "OECD_TECHNOLOGY_PATENT", "TIME_PERIOD", "OBS_VALUE", "COOPERATION_TYPE", "PARTNER_AREA"}
    missing = expected - set(df.columns)
    if missing:
        raise RuntimeError(f"OECD schema changed, missing columns: {missing}")
    return df[(df.COOPERATION_TYPE == "_Z") & (df.PARTNER_AREA == "_Z")]


def _select(df: pd.DataFrame, area: str, filt: dict[str, str]) -> pd.Series:
    m = df.REF_AREA == area
    for col, val in filt.items():
        m &= df[col] == val
    s = df[m].set_index("TIME_PERIOD").OBS_VALUE
    if s.index.duplicated().any():
        raise RuntimeError(f"Duplicate years for {area} {filt}")
    return s.astype(float)


def build(years: range) -> tuple[pd.DataFrame, list[dict]]:
    """Return (tidy frame, list of wide-row dicts)."""
    rows: list[dict] = []

    def add(sid: str, var: str, unit: str, src: str, code: str, s: pd.Series) -> None:
        rows.append({"series_id": sid, "gruppo": GROUP, "variabile": var, "unita": unit, "fonte": src,
                     "codice_dataset": code, **{str(y): (round(float(s[y]), 4) if y in s.index and pd.notna(s[y]) else None) for y in years}})

    es_it, es_eu = eurostat_long("IT"), eurostat_long("EU27_2020")
    lab = {"APPL": "richiedenti", "INVT": "inventori"}
    for cp in ("APPL", "INVT"):
        for unit, ulab, usfx in (("NR", "numero", "NR"), ("P_MHAB", "per milione di abitanti", "PMHAB")):
            s = es_it[(es_it.coop_ptn == cp) & (es_it.unit == unit)].set_index("year").value
            add(f"ES_PAT_EPO_{cp}_{usfx}", f"Domande di brevetto all'EPO - {lab[cp]} residenti in Italia (anno di deposito)",
                ulab, "Eurostat", ES_CODE, s)
        it = es_it[(es_it.coop_ptn == cp) & (es_it.unit == "NR")].set_index("year").value
        eu = es_eu[(es_eu.coop_ptn == cp) & (es_eu.unit == "NR")].set_index("year").value
        add(f"DE_PAT_EPO_{cp}_SHEU", f"Quota italiana sulle domande EPO dell'UE27 - {lab[cp]}",
            "% del totale UE27", "derivato (Eurostat)", f"{ES_CODE}: IT / EU27_2020 x 100", it / eu * 100)

    oe = oecd_frame()
    for sid, var, unit, filt in OECD_SERIES:
        s = _select(oe, "ITA", filt)
        if s.empty:
            raise RuntimeError(f"No OECD data for {sid}")
        add(sid, var, unit, "OECD", OECD_CODE, s)
    for sid, lab_ in (("OE_PAT_PCT_INVT_PRIO_NR", "domande PCT"), ("OE_PAT_TRIAD_INVT_PRIO_NR", "famiglie triadiche")):
        filt = next(f for i, _, _, f in OECD_SERIES if i == sid)
        share = _select(oe, "ITA", filt) / _select(oe, "W", filt) * 100
        add(sid.replace("_NR", "_SHW"), f"Quota italiana sul totale mondiale - {lab_} (inventori, anno di priorità)",
            "% del totale mondiale", "derivato (OECD)", f"{OECD_CODE}: ITA / W x 100", share)

    tidy = pd.DataFrame(rows).melt(id_vars=["series_id", "gruppo", "variabile", "unita", "fonte", "codice_dataset"],
                                   var_name="year", value_name="value").dropna(subset=["value"])
    tidy["year"] = tidy.year.astype(int)
    return tidy.sort_values(["series_id", "year"]), rows


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--outdir", type=Path, default=Path(__file__).resolve().parents[1] / "data" / "processed")
    ap.add_argument("--first-year", type=int, default=2000)
    ap.add_argument("--last-year", type=int, default=2026)
    a = ap.parse_args()
    tidy, rows = build(range(a.first_year, a.last_year + 1))
    a.outdir.mkdir(parents=True, exist_ok=True)
    tidy.to_csv(a.outdir / "italy_patent_series_2000_2025.csv", index=False)
    pd.DataFrame(rows).to_csv(a.outdir / "italy_patent_series_wide.csv", index=False)
    print(f"{len(rows)} series, {len(tidy)} observations -> {a.outdir}")


if __name__ == "__main__":
    main()

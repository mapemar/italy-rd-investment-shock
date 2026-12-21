#!/usr/bin/env python3
"""Observed public R&D gap: the data-based shock route of the QUEST-RD teaching core (v0.2).

Identifying assumption (Marco, 21 Dec 2026; decision D023, proposed): the extraordinary rise in
public-sector R&D (GOVERD + HERD) and in public R&D personnel from 2021 is attributed to the
PNRR/RRF, an extraordinary programme. Ordinary programmes (cohesion funds, the ordinary university
and research budget) are recurrent and are therefore part of the baseline, which is a log-linear
trend estimated on 2016-2019 (project counterfactual period; 2016 series break and 2020 Covid year
excluded). The gap = observed - trend, in 2019 prices (GDP deflator, project rule).

Business R&D is not treated this way: BERD does not rise above trend and no large PNRR measure
finances it, so private R&D stays endogenous in the model.

Input:  data/intermediate/quest_rd_teaching/eurostat_observed_gap.csv
        (scripts/quest_rd_fetch_calibration_data.py --observed-gap)
Output: data/intermediate/quest_rd_teaching/observed_public_rd_gap_v0_2.csv (one row per year)

Observed values, trend estimates and assumptions (2026, post-2026) are labelled in the output.
"""
from __future__ import annotations

import csv
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INP = ROOT / "data" / "intermediate" / "quest_rd_teaching" / "eurostat_observed_gap.csv"
OUT = ROOT / "data" / "intermediate" / "quest_rd_teaching" / "observed_public_rd_gap_v0_2.csv"

TREND_YEARS = (2016, 2017, 2018, 2019)
SHOCK_YEARS = tuple(range(2021, 2027))
BASE_YEAR = 2019
PUBLIC = ("GOV", "HES")  # performing sectors attributed to the PNRR; PNP stays in the baseline


def load(path: Path = INP) -> dict[str, dict[int, float]]:
    """Series -> {year: value}. Missing observations stay missing (no key)."""
    s: dict[str, dict[int, float]] = {}
    flags: dict[str, dict[int, str]] = {}
    with open(path, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["value"] != "":
                s.setdefault(r["series_id"], {})[int(r["year"])] = float(r["value"])
                flags.setdefault(r["series_id"], {})[int(r["year"])] = r["flag"]
    s["_flags"] = flags  # type: ignore[assignment]
    return s


def loglinear_trend(series: dict[int, float], years: tuple[int, ...] = TREND_YEARS) -> tuple[float, float]:
    """OLS of log(value) on year over `years`. Returns (intercept, slope). Fails if a year is missing."""
    missing = [y for y in years if y not in series]
    if missing:
        raise ValueError(f"trend years missing: {missing}")
    xs = list(years)
    ys = [math.log(series[y]) for y in xs]
    xm, ym = sum(xs) / len(xs), sum(ys) / len(ys)
    b = sum((x - xm) * (y - ym) for x, y in zip(xs, ys)) / sum((x - xm) ** 2 for x in xs)
    return ym - b * xm, b


def public_series(s: dict) -> dict[str, dict[int, float]]:
    """Real public R&D spending (EUR m, 2019 prices), public R&D personnel and researchers (FTE)."""
    defl = s["GDP_DEFL_2015"]
    years = sorted(set.intersection(*(set(s[f"GERD_{k}_MEUR"]) for k in PUBLIC)) & set(defl))
    real = {y: sum(s[f"GERD_{k}_MEUR"][y] for k in PUBLIC) * defl[BASE_YEAR] / defl[y] for y in years}
    fte = {y: sum(s[f"RDP_{k}_FTE"][y] for k in PUBLIC)
           for y in sorted(set.intersection(*(set(s[f"RDP_{k}_FTE"]) for k in PUBLIC)))}
    rse = {y: sum(s[f"RSE_{k}_FTE"][y] for k in PUBLIC)
           for y in sorted(set.intersection(*(set(s[f"RSE_{k}_FTE"]) for k in PUBLIC)))}
    return {"real_spend": real, "fte": fte, "researchers": rse}


def build_gap(s: dict, rule_2026: str = "hold_last") -> list[dict]:
    """Gap by year 2020-2030. 2021-2025 observed; 2026 by `rule_2026`; 2020 and 2027+ set to zero.

    rule_2026: 'hold_last' (2026 gap = last observed gap, PNRR runs to Aug 2026) or 'half' (50% of it).
    """
    ps = public_series(s)
    trends = {k: loglinear_trend(v) for k, v in ps.items()}
    defl, gdp = s["GDP_DEFL_2015"], s["GDP_CP_MEUR"]
    flags = s["_flags"]
    cost_fte_2019 = ps["real_spend"][BASE_YEAR] / ps["fte"][BASE_YEAR]  # EUR m per FTE, 2019
    last_obs = max(y for y in ps["real_spend"] if y in ps["fte"])
    rows = []
    for y in range(2020, 2031):
        row: dict = {"year": y}
        for k, v in ps.items():
            a, b = trends[k]
            tr = math.exp(a + b * y)
            row[f"{k}_trend"] = tr
            row[f"{k}_obs"] = v.get(y)
        if y in SHOCK_YEARS and y <= last_obs:
            status = "observed" + (" (provisional)" if "p" in flags["GERD_HES_MEUR"].get(y, "") else "")
            gs = ps["real_spend"][y] - row["real_spend_trend"]
            gf = ps["fte"][y] - row["fte_trend"]
            gr = ps["researchers"][y] - row["researchers_trend"]
        elif y in SHOCK_YEARS:
            prev = rows[-1]
            share = {"hold_last": 1.0, "half": 0.5}[rule_2026]
            status = f"assumption: {rule_2026} of {prev['year']} gap"
            gs, gf, gr = (share * prev[c] for c in ("gap_real_spend_eur_mn_2019", "gap_fte", "gap_researchers_fte"))
        else:
            status = "zero by rule (2020 Covid year / after PNRR end)"
            gs = gf = gr = 0.0
        row.update({"gap_status": status, "gap_real_spend_eur_mn_2019": gs, "gap_fte": gf,
                    "gap_researchers_fte": gr,
                    "gap_fte_valued_eur_mn_2019": gf * cost_fte_2019,
                    "cost_per_fte_2019_eur_mn": cost_fte_2019})
        # model input: % of same-year nominal GDP = real gap / real GDP (2019 prices)
        if y in gdp and y in defl:
            real_gdp = gdp[y] * defl[BASE_YEAR] / defl[y]
            gdp_status = "Eurostat"
        else:
            g1 = gdp[last_obs] / gdp[last_obs - 1]
            d1 = defl[last_obs] / defl[last_obs - 1]
            n = y - last_obs
            real_gdp = gdp[last_obs] * g1 ** n * defl[BASE_YEAR] / (defl[last_obs] * d1 ** n)
            gdp_status = "assumption (last nominal and deflator growth)"
        row["real_gdp_eur_mn_2019"] = real_gdp
        row["gdp_status"] = gdp_status
        row["spend_pct_gdp"] = 100 * gs / real_gdp
        row["fte_valued_pct_gdp"] = 100 * row["gap_fte_valued_eur_mn_2019"] / real_gdp
        rows.append(row)
    for k, (a, b) in trends.items():
        for r in rows:
            r[f"{k}_trend_growth"] = math.exp(b) - 1
    return rows


def write(rows: list[dict], out: Path = OUT) -> None:
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        for r in rows:
            w.writerow({k: (round(v, 6) if isinstance(v, float) else ("" if v is None else v)) for k, v in r.items()})


if __name__ == "__main__":
    rows = build_gap(load())
    write(rows)
    for r in rows:
        print(r["year"], r["gap_status"], round(r["gap_real_spend_eur_mn_2019"], 1), round(r["gap_fte"]),
              round(r["spend_pct_gdp"], 4), round(r["fte_valued_pct_gdp"], 4))
    print("trend growth", {k: round(rows[0][f"{k}_trend_growth"] * 100, 2) for k in ("real_spend", "fte", "researchers")})
    print("total spend gap 2021-26", round(sum(r["gap_real_spend_eur_mn_2019"] for r in rows), 1))

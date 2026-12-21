#!/usr/bin/env python3
"""QUEST-RD teaching core v0.2: same model as v0.1, shock from the observed public R&D gap.

The model (equations, calibration, solver) is unchanged and imported from
scripts/quest_rd_teaching_core.py. What changes is the shock:
  v0.1 (measure-based): additional R&D built bottom-up from PNRR measures (repo v0.2, EUR 1,575.3m)
  v0.2 (observed gap):  GOVERD+HERD above the 2016-2019 log-linear trend, attributed to the PNRR
                        (scripts/quest_rd_observed_gap.py; assumption in config observed_gap)

It also reports the model's public R&D labour in FTE (2019 average cost per FTE, Eurostat
rd_p_persocc and rd_e_gerdtot) and checks the R&D share of high-skilled labour against the FTE data.

Outputs: outputs/quest_rd_teaching/v0_2/ (results_by_year.csv, shock_observed_gap.csv,
comparison_v01_v02.csv, results_summary.md).
"""
from __future__ import annotations

import csv
import json
import runpy
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
CORE = runpy.run_path(str(ROOT / "scripts" / "quest_rd_teaching_core.py"), run_name="model")
GAP = runpy.run_path(str(ROOT / "scripts" / "quest_rd_observed_gap.py"), run_name="gap")
CONFIG = ROOT / "config" / "quest_rd_teaching_core_v0_2.json"
OUTDIR = ROOT / "outputs" / "quest_rd_teaching" / "v0_2"
INSTR = CORE["INSTR"]


def load_config() -> dict:
    return json.loads(CONFIG.read_text(encoding="utf-8"))


def observed_shock(cfg: dict) -> dict:
    """Shock rows in the core's format (G_RD_pct_gdp, PRIV_RD_pct_gdp) for the observed-gap scenarios."""
    raw = GAP["load"](ROOT / cfg["inputs"]["observed_gap_raw"])
    gaps = {"hold_last": GAP["build_gap"](raw, "hold_last"), "half": GAP["build_gap"](raw, "half")}
    share = cfg["observed_gap"]["attribution_share"]["central"]
    spec = {"obs_spend": ("hold_last", "spend_pct_gdp", "gap_real_spend_eur_mn_2019"),
            "obs_spend_2026half": ("half", "spend_pct_gdp", "gap_real_spend_eur_mn_2019"),
            "obs_fte": ("hold_last", "fte_valued_pct_gdp", "gap_fte_valued_eur_mn_2019")}
    rows = []
    for sc, (rule, col, eur) in spec.items():
        for r in gaps[rule]:
            if r["year"] not in GAP["SHOCK_YEARS"]:
                continue
            rows.append({"scenario": sc, "year": r["year"], "gap_status": r["gap_status"],
                         "additional_rd_eur_mn_2019": share * r[eur], "gap_fte": share * r["gap_fte"],
                         "G_RD_pct_gdp": share * r[col], "PRIV_RD_pct_gdp": 0.0})
    totals = {sc: sum(r["additional_rd_eur_mn_2019"] for r in rows if r["scenario"] == sc) for sc in spec}
    return {"rows": rows, "totals": totals, "gap": gaps["hold_last"]}


def fte_calibration(raw: dict, ss: dict, base_year: int = 2019) -> dict:
    """FTE per model unit of public R&D labour, and the R&D share of high-skilled labour: data vs model."""
    pub_sectors = ("GOV", "HES", "PNP")
    pub_eur = sum(raw[f"GERD_{k}_MEUR"][base_year] for k in pub_sectors)
    pub_fte = sum(raw[f"RDP_{k}_FTE"][base_year] for k in pub_sectors)
    bes_fte = raw["RDP_BES_FTE"][base_year]
    gdp = raw["GDP_CP_MEUR"][base_year]
    return {"public_fte_2019": pub_fte, "business_fte_2019": bes_fte,
            "public_cost_per_fte_eur_k": 1000 * pub_eur / pub_fte,
            "fte_per_model_unit_LRDg": pub_fte / ss["LRDg"],  # model unit = 1 x GDP_2019 at WH_ss
            "eur_mn_per_model_unit": gdp,
            "model_rd_share_of_H": (ss["LRDp"] + ss["LRDg"]) / ss["H"]}


def run(write: bool = False) -> dict:
    cfg = load_config()
    data = CORE["load_data"](cfg)
    targets = CORE["calibration_targets"](cfg, data)
    years = list(range(cfg["horizon"]["first_year"], cfg["horizon"]["last_year"] + 1))
    base = CORE["build_model"](cfg, targets)
    sol, ss = base["sol"], base["ss"]
    obs = observed_shock(cfg)
    v01 = CORE["build_shock"](cfg, data)  # measure-based shock, for comparison
    sims = {sc: CORE["simulate"](sol, CORE["shock_matrix"](obs, sc, years))
            for sc in ("obs_spend", "obs_spend_2026half", "obs_fte")}
    sims["obs_spend_mapB_IG"] = CORE["simulate"](sol, CORE["shock_matrix"](obs, "obs_spend", years, "IG"))
    alt = CORE["build_model"](cfg, targets, overrides={"public_rd_mapping": "substitute"})
    sims["obs_spend_mapA1"] = CORE["simulate"](alt["sol"], CORE["shock_matrix"](obs, "obs_spend", years))
    sims["v01_measures_central"] = CORE["simulate"](sol, CORE["shock_matrix"](v01, "central", years))
    raw = GAP["load"](ROOT / cfg["inputs"]["observed_gap_raw"])
    fte = fte_calibration(raw, ss)
    res = {"cfg": cfg, "years": years, "base": base, "obs": obs, "v01": v01, "sims": sims, "fte": fte}
    if write:
        write_outputs(res)
    return res


def write_outputs(res: dict) -> None:
    OUTDIR.mkdir(parents=True, exist_ok=True)
    ss, years, sims, fte = res["base"]["ss"], res["years"], res["sims"], res["fte"]
    pct = CORE["pct"]
    show = ["GDP", "Y", "TFP", "A", "AG", "LRDp", "LRDg", "H", "WH", "GERD", "D"]
    with open(OUTDIR / "results_by_year.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["scenario", "year"] + [f"{v}_dev_pct" for v in show] + ["LRDg_extra_fte", "LRDp_change_fte"])
        for sc, X in sims.items():
            cols = {v: pct(X, ss, v) for v in show}
            dg = X[:, CORE["IDX"]["LRDg"]] * fte["fte_per_model_unit_LRDg"]
            dp = cols["LRDp"] / 100 * fte["business_fte_2019"]
            for t, y in enumerate(years):
                w.writerow([sc, y] + [round(cols[v][t], 6) for v in show] + [round(dg[t]), round(dp[t])])
    with open(OUTDIR / "shock_observed_gap.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(res["obs"]["rows"][0].keys()))
        w.writeheader()
        w.writerows(res["obs"]["rows"])
    yi = {y: years.index(y) for y in (2021, 2023, 2024, 2025, 2026, 2030, 2040, 2050)}
    g = {sc: pct(X, ss, "GDP") for sc, X in sims.items()}
    with open(OUTDIR / "comparison_v01_v02.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["year", "shock_v01_measures_pct_gdp", "shock_v02_obs_spend_pct_gdp",
                    "gdp_v01_measures_pct", "gdp_v02_obs_spend_pct", "gdp_v02_obs_fte_pct",
                    "observed_public_fte_gap", "model_extra_public_fte_v02"])
        dg = sims["obs_spend"][:, CORE["IDX"]["LRDg"]] * fte["fte_per_model_unit_LRDg"]
        gap = {r["year"]: r for r in res["obs"]["gap"]}
        s1 = {r["year"]: r["G_RD_pct_gdp"] + r["PRIV_RD_pct_gdp"] for r in res["v01"]["rows"] if r["scenario"] == "central"}
        s2 = {r["year"]: r["G_RD_pct_gdp"] for r in res["obs"]["rows"] if r["scenario"] == "obs_spend"}
        for y in range(2021, 2031):
            t = years.index(y)
            w.writerow([y, round(s1.get(y, 0.0), 5), round(s2.get(y, 0.0), 5), round(g["v01_measures_central"][t], 5),
                        round(g["obs_spend"][t], 5), round(g["obs_fte"][t], 5),
                        round(gap[y]["gap_fte"]) if y in gap else "", round(dg[t])])
    names = {"obs_spend": "v0.2 observed gap, spending (central)", "obs_spend_2026half": "v0.2 spending, 2026 halved (low)",
             "obs_fte": "v0.2 observed gap, FTE valued at 2019 cost (high)", "obs_spend_mapB_IG": "v0.2 central, mapping B (public capital)",
             "obs_spend_mapA1": "v0.2 central, mapping A1 (substitute)", "v01_measures_central": "v0.1 measure-based shock (central, comparison)"}
    lines = [f"# QUEST-RD teaching core: results ({res['cfg']['version']})", "",
             "Shock: public R&D (GOVERD+HERD) above its 2016-2019 log-linear trend, 2019 prices, attributed to the PNRR "
             "(assumption, proposed decision D023). 2026 = 2025 gap (assumption); zero from 2027. Anticipated in 2021.", "",
             "GDP, % deviation from baseline:", "",
             "| Scenario | " + " | ".join(str(y) for y in yi) + " | Peak |", "|---|" + "---:|" * (len(yi) + 1)]
    for sc in names:
        lines.append(f"| {names[sc]} | " + " | ".join(f"{g[sc][i]:.4f}" for i in yi.values()) + f" | {g[sc].max():.4f} |")
    lines += ["", "Shock totals 2021-2026 (EUR m, 2019 prices): " + ", ".join(f"{k} {v:.1f}" for k, v in res["obs"]["totals"].items())
              + f"; v0.1 measure-based central {res['v01']['totals']['central']:.1f} (current prices)", "",
              f"FTE calibration: public R&D personnel 2019 {fte['public_fte_2019']:,.0f} FTE (GOV+HES+PNP), "
              f"average cost EUR {fte['public_cost_per_fte_eur_k']:.1f}k per FTE; business {fte['business_fte_2019']:,.0f} FTE. "
              f"Model R&D share of high-skilled labour {100 * fte['model_rd_share_of_H']:.1f}%.", ""]
    (OUTDIR / "results_summary.md").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    GAP["write"](GAP["build_gap"](GAP["load"]()))
    r = run(write="--no-write" not in sys.argv)
    ss = r["base"]["ss"]
    for sc, X in r["sims"].items():
        print(sc, np.round(CORE["pct"](X, ss, "GDP")[[0, 2, 3, 4, 5, 9, 19, 29]], 4))
    print("totals", {k: round(v, 1) for k, v in r["obs"]["totals"].items()})
    print("fte", {k: round(v, 4) for k, v in r["fte"].items()})

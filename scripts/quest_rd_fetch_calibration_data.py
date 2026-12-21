#!/usr/bin/env python3
"""Fetch the Eurostat series used to calibrate the QUEST-RD teaching core (Italy, 2019).

Writes data/intermediate/quest_rd_teaching/eurostat_calibration.csv with one row per
series and year, including the dataset 'updated' stamp (edition date) and the query URL.
Missing observations stay missing; nothing is imputed here.
"""
from __future__ import annotations

import csv
import json
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

BASE = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/"
OUT = Path("data/intermediate/quest_rd_teaching/eurostat_calibration.csv")
OUT_GAP = Path("data/intermediate/quest_rd_teaching/eurostat_observed_gap.csv")

# series_id: (dataset, filter params, unit label, description)
SERIES: dict[str, tuple[str, dict, str, str]] = {
    "GDP_CP_MEUR": ("nama_10_gdp", {"na_item": "B1GQ", "unit": "CP_MEUR", "sinceTimePeriod": "2015"},
                    "EUR million, current prices", "GDP at market prices"),
    "GOV_DEBT_PC_GDP": ("gov_10dd_edpt1", {"na_item": "GD", "sector": "S13", "unit": "PC_GDP",
                        "sinceTimePeriod": "2019", "untilTimePeriod": "2019"},
                        "% of GDP", "General government gross debt (EDP)"),
    "GOV_GFCF_PC_GDP": ("gov_10a_main", {"na_item": "P51G", "sector": "S13", "unit": "PC_GDP",
                        "sinceTimePeriod": "2019", "untilTimePeriod": "2019"},
                        "% of GDP", "General government gross fixed capital formation"),
    "GOV_CONS_PC_GDP": ("gov_10a_main", {"na_item": "P3", "sector": "S13", "unit": "PC_GDP",
                        "sinceTimePeriod": "2019", "untilTimePeriod": "2019"},
                        "% of GDP", "General government final consumption expenditure"),
    "COMP_EMPL_PC_GDP": ("nama_10_gdp", {"na_item": "D1", "unit": "PC_GDP",
                         "sinceTimePeriod": "2019", "untilTimePeriod": "2019"},
                         "% of GDP", "Compensation of employees (excludes self-employed income)"),
    "EMP_TOTAL_THS": ("lfsa_egaed", {"sex": "T", "age": "Y15-64", "isced11": "TOTAL", "unit": "THS_PER",
                      "sinceTimePeriod": "2019", "untilTimePeriod": "2019"},
                      "thousand persons", "Employment 15-64, all education levels"),
    "EMP_TERTIARY_THS": ("lfsa_egaed", {"sex": "T", "age": "Y15-64", "isced11": "ED5-8", "unit": "THS_PER",
                         "sinceTimePeriod": "2019", "untilTimePeriod": "2019"},
                         "thousand persons", "Employment 15-64, tertiary education (ISCED 5-8)"),
    "GERD_BES_MEUR": ("rd_e_gerdtot", {"sectperf": "BES", "unit": "MIO_EUR", "sinceTimePeriod": "2015"},
                      "EUR million, current prices", "Intramural R&D, business enterprise sector"),
    "GERD_GOV_MEUR": ("rd_e_gerdtot", {"sectperf": "GOV", "unit": "MIO_EUR", "sinceTimePeriod": "2015"},
                      "EUR million, current prices", "Intramural R&D, government sector"),
    "GERD_HES_MEUR": ("rd_e_gerdtot", {"sectperf": "HES", "unit": "MIO_EUR", "sinceTimePeriod": "2015"},
                      "EUR million, current prices", "Intramural R&D, higher education sector"),
    "GERD_PNP_MEUR": ("rd_e_gerdtot", {"sectperf": "PNP", "unit": "MIO_EUR", "sinceTimePeriod": "2015"},
                      "EUR million, current prices", "Intramural R&D, private non-profit sector"),
}

# Series for the observed public R&D gap (v0.2 shock route): R&D spending and R&D personnel (FTE)
# by performing sector, GDP deflator and nominal GDP, 2014 onwards. Written to OUT_GAP.
OBS_SERIES: dict[str, tuple[str, dict, str, str]] = {
    "GDP_CP_MEUR": ("nama_10_gdp", {"na_item": "B1GQ", "unit": "CP_MEUR", "sinceTimePeriod": "2014"},
                    "EUR million, current prices", "GDP at market prices"),
    "GDP_DEFL_2015": ("nama_10_gdp", {"na_item": "B1GQ", "unit": "PD15_EUR", "sinceTimePeriod": "2014"},
                      "index, 2015 = 100", "GDP price deflator"),
    **{f"GERD_{s}_MEUR": ("rd_e_gerdtot", {"sectperf": s, "unit": "MIO_EUR", "sinceTimePeriod": "2014"},
                          "EUR million, current prices", f"Intramural R&D expenditure, sector {s}")
       for s in ("BES", "GOV", "HES", "PNP")},
    **{f"RDP_{s}_FTE": ("rd_p_persocc", {"sectperf": s, "prof_pos": "TOTAL", "sex": "T", "unit": "FTE",
                                         "sinceTimePeriod": "2014"},
                        "full-time equivalent", f"R&D personnel (all occupations), sector {s}")
       for s in ("BES", "GOV", "HES", "PNP")},
    **{f"RSE_{s}_FTE": ("rd_p_persocc", {"sectperf": s, "prof_pos": "RSE", "sex": "T", "unit": "FTE",
                                         "sinceTimePeriod": "2014"},
                        "full-time equivalent", f"Researchers, sector {s}")
       for s in ("BES", "GOV", "HES")},
}


def fetch(dataset: str, params: dict) -> tuple[dict, str]:
    query = urllib.parse.urlencode({"geo": "IT", "lang": "en", **params})
    url = f"{BASE}{dataset}?{query}"
    req = urllib.request.Request(url, headers={"User-Agent": "research-client/1.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.load(resp), url


def main(series: dict[str, tuple[str, dict, str, str]] = SERIES, out: Path = OUT) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    extracted = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    rows = []
    for sid, (dataset, params, unit, desc) in series.items():
        js, url = fetch(dataset, params)
        if len(js["id"]) and any(js["size"][i] != 1 for i, d in enumerate(js["id"]) if d != "time"):
            raise ValueError(f"{sid}: filter is not unique, sizes {dict(zip(js['id'], js['size']))}")
        tindex = js["dimension"]["time"]["category"]["index"]
        flags = js.get("status", {})
        for year, pos in sorted(tindex.items(), key=lambda kv: kv[1]):
            val = js.get("value", {}).get(str(pos))
            rows.append({"series_id": sid, "dataset": dataset, "description": desc, "unit": unit,
                         "year": year, "value": "" if val is None else val, "flag": flags.get(str(pos), ""),
                         "dataset_updated": js.get("updated", ""), "extracted_at_utc": extracted,
                         "source_url": url})
    with out.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {out} ({len(rows)} rows)")


if __name__ == "__main__":
    import sys
    if "--observed-gap" in sys.argv:
        main(OBS_SERIES, OUT_GAP)
    else:
        main()

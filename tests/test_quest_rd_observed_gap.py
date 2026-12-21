"""Tests for the observed public R&D gap shock (v0.2) and its model run."""
import math
import runpy
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
GAP = runpy.run_path(str(ROOT / "scripts" / "quest_rd_observed_gap.py"), run_name="gap")
V2 = runpy.run_path(str(ROOT / "scripts" / "quest_rd_teaching_core_v0_2.py"), run_name="v2")


@pytest.fixture(scope="module")
def raw():
    return GAP["load"]()


def test_loglinear_trend_recovers_exact_growth():
    s = {y: 100 * 1.02 ** (y - 2016) for y in range(2016, 2020)}
    a, b = GAP["loglinear_trend"](s)
    assert math.exp(b) - 1 == pytest.approx(0.02, abs=1e-12)


def test_trend_fails_on_missing_year():
    with pytest.raises(ValueError):
        GAP["loglinear_trend"]({2016: 1.0, 2017: 1.0, 2019: 1.0})


def test_gap_is_zero_on_average_in_trend_window(raw):
    ps = GAP["public_series"](raw)
    for k, v in ps.items():
        a, b = GAP["loglinear_trend"](v)
        resid = [math.log(v[y]) - (a + b * y) for y in GAP["TREND_YEARS"]]
        assert sum(resid) == pytest.approx(0.0, abs=1e-10)


def test_gap_rows_status_and_zero_outside_window(raw):
    rows = {r["year"]: r for r in GAP["build_gap"](raw)}
    assert rows[2020]["gap_real_spend_eur_mn_2019"] == 0.0
    assert rows[2027]["gap_real_spend_eur_mn_2019"] == 0.0
    assert rows[2026]["gap_status"].startswith("assumption")
    assert rows[2026]["gap_real_spend_eur_mn_2019"] == pytest.approx(rows[2025]["gap_real_spend_eur_mn_2019"])
    half = {r["year"]: r for r in GAP["build_gap"](raw, "half")}
    assert half[2026]["gap_fte"] == pytest.approx(0.5 * rows[2025]["gap_fte"])


def test_pct_gdp_is_real_ratio(raw):
    r = {x["year"]: x for x in GAP["build_gap"](raw)}[2024]
    assert r["spend_pct_gdp"] == pytest.approx(100 * r["gap_real_spend_eur_mn_2019"] / r["real_gdp_eur_mn_2019"])


def test_v02_run_reproduces_v01_comparison_and_uses_g_rd_only():
    res = V2["run"](write=False)
    assert all(r["PRIV_RD_pct_gdp"] == 0.0 for r in res["obs"]["rows"])
    assert res["v01"]["totals"]["central"] == pytest.approx(1575.3, abs=0.1)
    assert res["obs"]["totals"]["obs_spend"] > res["obs"]["totals"]["obs_spend_2026half"]

"""Tests for the QUEST-RD teaching core (scripts/quest_rd_teaching_core.py)."""
import runpy
from pathlib import Path

import numpy as np
import pytest

NS = runpy.run_path(str(Path(__file__).resolve().parents[1] / "scripts" / "quest_rd_teaching_core.py"), run_name="model")


@pytest.fixture(scope="module")
def res():
    return NS["run"](write=False)


def test_steady_state_residuals_zero(res):
    b = res["base"]
    xs = np.array([b["ss"][v] for v in NS["VARS"]])
    r = NS["residuals"](xs, xs, xs, np.zeros(len(NS["INSTR"])), b["p"], b["ss"], b["der"])
    assert np.max(np.abs(r)) < 1e-10


def test_solution_is_stable_and_determinate(res):
    sol = res["base"]["sol"]
    assert sol["rho"] < 1 and sol["resid"] < 1e-8
    assert sol["n_stable"] == len(NS["VARS"])


def test_recursive_news_solution_equals_stacked(res):
    assert res["check_stacked"] < 1e-8


def test_linearity_instruments_add_up(res):
    s = res["sims"]
    assert np.max(np.abs(s["central"] - s["central_G_RD"] - s["central_PRIV"])) < 1e-12


def test_shock_totals_match_repo(res):
    t = res["shock"]["totals"]
    assert t["central"] == pytest.approx(1575.3, abs=0.1)
    assert t["low"] == pytest.approx(629.7, abs=0.1)
    assert t["high"] == pytest.approx(2658.4, abs=0.2)


def test_private_cofinancing_rows_reproduce_v02_total(res):
    priv = sum(m["additional_rd_central_eur_mn"] for m in res["measures"] if m["instrument"] == "PRIV_RD")
    assert priv == pytest.approx(72.1, abs=0.1)


def test_no_missing_value_coerced_to_zero(res):
    years = {r["year"] for r in res["shock"]["rows"]}
    assert years == set(range(2021, 2027))

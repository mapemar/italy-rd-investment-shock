"""Offline tests for scripts/fetch_patent_series.py with synthetic fixtures."""

import importlib.util
import json
from pathlib import Path

import pandas as pd
import pytest

SPEC = importlib.util.spec_from_file_location(
    "fetch_patent_series", Path(__file__).resolve().parents[1] / "scripts" / "fetch_patent_series.py"
)
fps = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(fps)


def _fake_eurostat() -> bytes:
    # dims: freq(1) x coop_ptn(2) x unit(1) x geo(1) x time(2); one value left missing
    return json.dumps({
        "id": ["freq", "coop_ptn", "unit", "geo", "time"],
        "size": [1, 2, 1, 1, 2],
        "dimension": {
            "freq": {"category": {"index": {"A": 0}}},
            "coop_ptn": {"category": {"index": {"APPL": 0, "INVT": 1}}},
            "unit": {"category": {"index": {"NR": 0}}},
            "geo": {"category": {"index": {"IT": 0}}},
            "time": {"category": {"index": {"2020": 0, "2021": 1}}},
        },
        "value": {"0": 10, "1": 11, "2": 20},
    }).encode()


def test_eurostat_decoding_maps_flat_index_and_keeps_missing(monkeypatch):
    monkeypatch.setattr(fps, "_get", lambda url, accept=None: _fake_eurostat())
    df = fps.eurostat_long("IT")
    got = {(r.coop_ptn, r.year): r.value for r in df.itertuples()}
    assert got == {("APPL", 2020): 10, ("APPL", 2021): 11, ("INVT", 2020): 20}
    assert ("INVT", 2021) not in got  # missing stays missing, not zero


def test_select_filters_and_rejects_duplicates():
    base = dict(PATENT_AUTHORITIES="6F0", MEASURE="AP", REF_AREA="ITA")
    df = pd.DataFrame([{**base, "TIME_PERIOD": 2020, "OBS_VALUE": 1.5},
                       {**base, "MEASURE": "GR", "TIME_PERIOD": 2020, "OBS_VALUE": 9.0}])
    s = fps._select(df, "ITA", {"PATENT_AUTHORITIES": "6F0", "MEASURE": "AP"})
    assert s.to_dict() == {2020: 1.5}
    with pytest.raises(RuntimeError):
        fps._select(pd.concat([df, df]), "ITA", {"MEASURE": "AP"})

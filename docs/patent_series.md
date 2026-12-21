# Italian patent series (Eurostat and OECD)

Added 2026-12-21. Script: `scripts/fetch_patent_series.py`. Outputs: `data/processed/italy_patent_series_2000_2025.csv` (tidy) and `data/processed/italy_patent_series_wide.csv` (one row per series, years in columns, same layout as the project's annual R&D database).

## Series

| Source | Dataset | Content | Coverage |
|---|---|---|---|
| Eurostat | `pat_ep_tot` (also `sdg_09_40`), EPO Patent Index data | EPO applications by applicant's / inventor's residence, number and per million inhabitants, filing year | 2004-2025 |
| OECD | `OECD.STI.PIE, DSD_PATENTS@DF_PATENTS` | EPO, PCT, USPTO applications; triadic and IP5 families; inventor country, priority year; fractional counts; OECD nowcasts (`TOTAL_EST`) for EPO and triadic | 2000-2022 (nowcasts to 2023) |
| OECD | same | EPO grants by grant year (applicant) | 2000-2024 |
| OECD | same | EPO applications by technology (ICT, pharma, biotech, medical, AI, environment), applicant, filing year | 2000-2023 |
| Derived | - | Italy share of EU27 EPO applications; Italy share of world PCT and triadic | as sources |

Derived rows are tagged `derivato (...)` in `fonte`; the formula is in `codice_dataset`. Values are copied as published; missing values stay missing.

## Caveats

- The last OECD priority year is truncated (18-month publication lag, and family completion for triadic/IP5): triadic 2022 and USPTO 2022 are far below trend. Use the OECD nowcasts for 2022-2023.
- Eurostat filing-year and OECD priority-year series are not comparable year by year.
- Eurostat's historical patent tables (`pat_ep_ntot`, `pat_ep_nipc`, `pat_ep_nnac2`, NUTS tables) stop in 2012-2017 and use a different methodology; they are not spliced.
- National filings at the Italian office (UIBM) and WIPO office-level statistics are not included: the hosts are not reachable from the current environment.

## Role in the model

Patents are an endogenous intermediate outcome (R&D spending -> new designs -> knowledge stock -> TFP), not a shock input; entering them as an input would double count the R&D shock. Uses: proxy for the flow of new designs in the QUEST-RD ideas production function (perpetual-inventory knowledge stock), pre-RRF calibration check of the elasticity of patents to research input (2016-2019, consistent with D-series counterfactual choices), distance-to-frontier measure (EU27/world shares), and ex post validation as 2024+ data arrive. Given 1-3 year lags from R&D to priority filing and the truncation above, current data cannot yet show PNRR effects.

# Candidate macro-model input specification — QUEST-RD reference

**Status:** Research/interface note; not a calibrated Italian model input dataset.  
**Reference paper:** Pfeiffer, P., Varga, J. and in 't Veld, J. (2024), “Unleashing potential: Model-based reform benchmarking for EU Member States”, *European Journal of Political Economy* 83, 102535. DOI: https://doi.org/10.1016/j.ejpoleco.2024.102535  
**Project boundary:** This note supports the PNRR-centred Italy R&D Investment Shock estimand already defined in `docs/methodology.md`. It does not expand the headline policy perimeter.

## 1. Purpose and interpretation

The paper provides a useful QUEST-RD-based reference for translating policy changes into macroeconomic channels. Its R&D mechanism is only one part of a multi-country general-equilibrium model. The project must not assume that the full model can be replicated from this paper alone, nor treat its EU-wide calibrated parameters as Italy-specific estimates.

The macro-model interface should remain modular until the receiving model's equations, variable names, units, institutional coverage, sectoral dimensions and timing conventions are obtained.

## 2. Input layers

Keep the following layers distinct in the data architecture.

### A. Observed initial conditions and macroeconomic state

Candidate inputs required by a model of this family include:

- National accounts: GDP, consumption, investment, government expenditure, trade and price/deflator series.
- Labour market: population and labour force; employment, wages and participation/non-participation rates.
- Skills: low-, medium- and high-skilled labour/population shares and corresponding wages or efficiency units.
- Fiscal state: tax rates, social contributions, transfers, benefits, public debt and relevant government investment/purchases.
- External linkages: bilateral trade/import shares and openness; foreign macroeconomic and knowledge variables where the multi-country structure requires them.
- Model-specific capital and asset stocks, including tangible and intangible capital where required.

These are candidate state/calibration inputs, not all direct policy shocks. Preserve source, dataset code, vintage, units, price basis, frequency and transformations.

### B. R&D and knowledge-production inputs

The paper's knowledge-production equation (equation 8) is:

`ΔA_t = υ A_(t-1)^φ (A*_(t-1))^ψ (L_RD,t)^λ − δ_A A_(t-1)`

where:

- `A`: domestic knowledge stock;
- `A*`: foreign knowledge stock;
- `L_RD`: labour employed in R&D;
- `υ`: efficiency/productivity parameter of knowledge production;
- `φ`: elasticity with respect to the domestic knowledge stock;
- `ψ`: elasticity with respect to foreign knowledge;
- `λ`: elasticity with respect to R&D labour;
- `δ_A`: depreciation/obsolescence rate of the knowledge stock.

The paper reports EU benchmark values `φ = 0.44`, `ψ = 0.54` and `λ = 0.59`, drawing on Bottazzi and Peri (2007) and Pessoa (2005). These are **paper-specific EU calibration values**, not Italian estimates or default project parameters. The paper's robustness exercises materially change assumptions on diminishing returns and foreign spillovers; preserve ranges/scenarios rather than hard-coding one calibration.

Potential data sources to investigate, subject to metadata and concept checks:

- Eurostat/OECD/ISTAT R&D statistics for GERD and performing sectors (BERD, GOVERD, HERD), funding sources, R&D personnel and FTE.
- Patent/knowledge-stock datasets only as complementary proxies; patents are not equivalent to the full stock of knowledge.
- Foreign knowledge and spillovers require a defined country/industry weighting scheme; do not substitute a simple foreign GERD sum without justification.
- Knowledge-stock construction requires an explicit initial stock, R&D/knowledge investment series, price deflator and depreciation assumption.

### C. Policy inputs and shocks

In the paper, the R&D policy indicator is public R&D subsidy as a percentage of GDP, mapped directly to the model's R&D wage subsidy `s_RD`, with a stylised five-year implementation period (Table 2).

For this project, do not map the whole fiscal census or all public support mechanically into `s_RD`. First construct the annual, measure-level bridge:

1. policy appropriation/authorisation;
2. commitments;
3. cash payments/disbursements;
4. final-beneficiary expenditure;
5. Frascati-eligible R&D expenditure;
6. share performed by resident units in Italy;
7. additional share relative to the explicit counterfactual;
8. year in which R&D is performed.

The primary policy-to-model handoff is additional domestic R&D actually performed in Italy, with separate dimensions for performing sector, funding source and type of R&D where supported by the receiving model. A public wage subsidy variable is appropriate only where the model's instrument definition and the empirical policy channel match.

Maintain separate shocks for direct public R&D, business R&D incentives, and other channels if the receiving model supports them. VC/fund commitments, loans, guarantees and broad innovation proxies must not be relabelled as Frascati R&D shocks. The already-adopted DTF/GTF broad innovation proxy remains a separately labelled supplementary output, never official GERD/BERD.

### D. Structural and institutional indicators

The paper's wider reform exercise also uses indicators for:

- product-market regulation and entry costs;
- labour and consumption tax measures;
- skill shares and PISA;
- labour-force non-participation by age/skill;
- unemployment-benefit replacement rates.

These are not all necessary for a stand-alone R&D shock simulation. Include them only if the selected macro model has corresponding equations and the policy scenario changes those variables. Do not mix unrelated structural-reform shocks into the PNRR R&D shock.

### E. Parameters and scenario assumptions

Create a parameter register with, at minimum:

- stable parameter ID and symbol;
- definition, economic interpretation and equation;
- value/range and unit;
- country/sector applicability;
- source and exact citation/page/equation;
- estimation or calibration method;
- vintage and status (observed / estimated / calibrated / assumed);
- scenario (low/central/high);
- uncertainty and sensitivity treatment;
- reviewer/validation status.

Potential parameters include knowledge elasticities, R&D labour elasticity, knowledge depreciation, R&D productivity, spillover weights, labour-skill substitution, capital depreciation, adjustment costs, price/wage rigidities and implementation lags. Do not populate parameters without model-specific evidence.

## 3. Data architecture proposed for the interface

These are proposed logical tables, not yet implemented physical schemas:

| Table | Contents | Key dimensions |
|---|---|---|
| `macro_initial_conditions` | Macro and fiscal state variables | country, year, variable, unit, vintage |
| `rd_statistics` | GERD and sector/funding breakdowns, R&D personnel | country, year, performer, funder, R&D type |
| `knowledge_stock_inputs` | Domestic/foreign knowledge stocks and construction inputs | country, year, measure, method |
| `policy_model_shocks` | Additional R&D shocks mapped from measures | measure_id, year_performed, channel, performer, funder |
| `model_parameters` | Parameters and scenario values | parameter_id, model_version, country, scenario |
| `model_mapping` | Explicit bridge from project output concepts to model variables | project_variable, model_variable, unit, transformation |

Every observation must retain source lineage and distinguish raw, extracted, harmonised, estimated and validated states. Missing values must remain missing rather than be converted to zero.

## 4. Minimum handoff contract

Before implementation against a particular macro model, obtain:

1. Model name/version and equations or technical documentation.
2. Required variable names and economic definitions.
3. Units (levels, ratios, percentage points, growth rates), nominal/real basis and price base.
4. Annual/quarterly frequency and start/end dates.
5. Sector split and whether funding source or performing sector is represented.
6. Baseline calibration and initial stocks.
7. Shock timing, persistence, implementation and adjustment profile.
8. Fiscal closure, financing assumptions and treatment of tax credits/grants/equity/loans.
9. Output variables and simulation horizons.
10. Required file format/API and validation tests.

Until these are supplied, produce model-agnostic annual additional-R&D series with documented dimensions and uncertainty; do not claim a QUEST-RD-ready calibration.

## 5. Paper-specific evidence and cautions

- Equation (8), p. 5: semi-endogenous knowledge production using domestic and foreign knowledge stocks and R&D labour.
- Equations (9)–(10), p. 5: research-sector decisions and a wage subsidy for R&D labour.
- Table 2, p. 8: R&D subsidy (% GDP) mapped to `s_RD`, with a stylised five-year timing assumption.
- Calibration, pp. 6–7: EU parameter values and data sources; these are not Italian estimates.
- Section 4.5, p. 12: the exercise focuses on public subsidies to private R&D; public research institutes/universities may have different transmission channels and potentially different spillovers.
- Section 6, pp. 18–20: sensitivity to R&D productivity, knowledge spillovers and technology dynamics.
- Section 1, p. 2: the authors caution that stylised benchmarking simulations cannot be directly applied to concrete country reforms without mapping policy depth/scope into model variables.

## 6. Immediate project tasks

1. Keep the existing PNRR estimand, accounting bridge and additionality rules unchanged.
2. Consolidate the official statistical baseline for GERD by performing sector and funding source, GBARD separately, and R&D personnel/FTE.
3. Define candidate domestic and foreign knowledge-stock measures and test data availability/consistency.
4. Maintain instrument-specific additionality estimates and performance-year timing before model mapping.
5. Obtain the actual receiving model specification; then complete a variable-by-variable mapping and parameter audit.
6. Design a small pilot with transparent shocks and sensitivity ranges before attempting a full structural-model simulation.

**Not yet done:** no new data have been downloaded, no Italian parameter has been estimated, no QUEST-RD simulation has been run, and no existing methodology/decision has been superseded by this note.

#!/usr/bin/env python3
"""Build the QUEST-RD teaching-core workbook (openpyxl), live formulas wherever Excel can compute.

Re-runs the model script with runpy so that inputs and outputs are shared. Things Excel cannot
do live (solving the rational-expectations model, fitting chi) enter as blue input blocks
(Solution sheet); everything after them is live (MMULT simulation, results, multipliers).
Colour code: blue = input, black = formula, green = link to another sheet,
yellow fill = key assumption, green fill = main result.
"""
from __future__ import annotations

import contextlib
import io
import runpy
import sys
from datetime import date
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from openpyxl import Workbook
from openpyxl.chart import LineChart, Reference
from openpyxl.comments import Comment
from openpyxl.drawing.image import Image
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as CL
from openpyxl.worksheet.formula import ArrayFormula

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs" / "quest_rd_teaching"
XLSX = OUT / "quest_rd_teaching_core_v0_1.xlsx"

with contextlib.redirect_stdout(io.StringIO()):
    NS = runpy.run_path(str(ROOT / "scripts" / "quest_rd_teaching_core.py"), run_name="model")
RES = NS["run"](write=True)
VARS, INSTR, EQ_TEXT, VAR_DESC = NS["VARS"], NS["INSTR"], NS["EQ_TEXT"], NS["VAR_DESC"]
CFG, BASE = RES["cfg"], RES["base"]
SS, DER, P_ACT = BASE["ss"], BASE["der"], BASE["p"]
YEARS = RES["years"]
J = CFG["horizon"]["news_leads"]
NV, NK = len(VARS), len(INSTR)
RUN_DATE = date.today().isoformat()

BLUE = Font(color="0000FF")
BLACK = Font(color="000000")
GREEN = Font(color="008000")
BOLD = Font(bold=True)
TITLE = Font(bold=True, size=14)
YELLOW = PatternFill("solid", fgColor="FFFF99")
GFILL = PatternFill("solid", fgColor="C6EFCE")
HEAD = PatternFill("solid", fgColor="D9E1F2")
THIN = Border(bottom=Side(style="thin", color="999999"))
WRAP = Alignment(wrap_text=True, vertical="top")

wb = Workbook()


def sheet(name: str, title: str, sub: str = ""):
    ws = wb.create_sheet(name)
    ws["A1"] = title
    ws["A1"].font = TITLE
    if sub:
        ws["A2"] = sub
        ws["A2"].alignment = Alignment(wrap_text=False)
    return ws


def put(ws, ref: str, value, font=None, fill=None, fmt: str | None = None, comment: str | None = None):
    c = ws[ref]
    c.value = value
    if font is None:
        font = GREEN if isinstance(value, str) and value.startswith("=") and "!" in value and \
            all(op not in value[1:] for op in "+-*/(") else (BLACK if isinstance(value, str) and value.startswith("=") else BLUE)
    c.font = font
    if fill:
        c.fill = fill
    if fmt:
        c.number_format = fmt
    if comment:
        c.comment = Comment(comment, "model")
    return c


def header(ws, row: int, labels: list[str], col0: int = 1):
    for i, lab in enumerate(labels):
        c = ws.cell(row=row, column=col0 + i, value=lab)
        c.font = BOLD
        c.fill = HEAD
        c.alignment = WRAP


def widths(ws, w: dict):
    for k, v in w.items():
        ws.column_dimensions[k].width = v


# ============================================================================ Data
wsD = sheet("Data", "Data: Eurostat calibration series (Italy)",
            "Fetched by scripts/quest_rd_fetch_calibration_data.py. Blue = input; edition date and URL per row.")
header(wsD, 4, ["series_id", "description", "unit", "year", "dataset", "value", "edition (dataset updated)", "source URL"])
DCELL: dict = {}
r = 5
for sid, years_vals in RES["data"]["series"].items():
    ds, upd, url, desc, unit = RES["data"]["meta"][sid]
    for y, val in sorted(years_vals.items()):
        wsD.cell(r, 1, sid); wsD.cell(r, 2, desc); wsD.cell(r, 3, unit); wsD.cell(r, 4, y); wsD.cell(r, 5, ds)
        put(wsD, f"F{r}", val, BLUE, comment=f"Eurostat {ds}, updated {upd}")
        wsD.cell(r, 7, upd); wsD.cell(r, 8, url)
        DCELL[(sid, y)] = f"Data!$F${r}"
        r += 1
widths(wsD, {"A": 20, "B": 44, "C": 24, "D": 7, "E": 14, "F": 14, "G": 24, "H": 60})

# ============================================================================ Parameters
wsP = sheet("Parameters", "Parameters (central / low / high). Active column drives the Calibration sheet.",
            "Yellow = key assumption. Changing an active value updates the steady state live; the dynamics (Solution sheet) "
            "only change after re-running the Python model.")
header(wsP, 4, ["key", "symbol", "description", "central", "low", "high", "ACTIVE", "basis"])
PC: dict = {}
r = 5
for name, spec in CFG["parameters"].items():
    act = P_ACT[name]
    wsP.cell(r, 1, name); wsP.cell(r, 2, spec["symbol"]); wsP.cell(r, 3, spec["desc"])
    for j, case in enumerate(("central", "low", "high")):
        put(wsP, f"{'DEF'[j]}{r}", spec[case], BLUE)
    put(wsP, f"G{r}", act, BLUE, YELLOW if spec["key"] else None,
        comment=("Fitted in Python to the QUEST-RD benchmark (see Check)" if spec["central"] == "fit_benchmark" else None))
    wsP.cell(r, 8, spec["basis"]).alignment = WRAP
    PC[name] = f"Parameters!$G${r}"
    r += 1
wsP.cell(r, 1, "public_rd_mapping"); wsP.cell(r, 2, "map"); wsP.cell(r, 3, "How public (HERD/GOVERD) research enters knowledge production: complement (A2) or substitute (A1)")
put(wsP, f"D{r}", CFG["public_rd_mapping"]["central"], BLUE)
put(wsP, f"G{r}", P_ACT["public_rd_mapping"], BLUE, YELLOW)
wsP.cell(r, 8, CFG["public_rd_mapping"]["basis"]).alignment = WRAP
PC["public_rd_mapping"] = f"Parameters!$G${r}"
r += 1
wsP.cell(r, 1, "rd_subsidy_gdp"); wsP.cell(r, 2, "s_RD budget"); wsP.cell(r, 3, "Baseline R&D subsidy to business, % of GDP (fraction)")
put(wsP, f"G{r}", CFG["calibration_targets"]["rd_subsidy_gdp"]["value"], BLUE)
wsP.cell(r, 8, CFG["calibration_targets"]["rd_subsidy_gdp"]["basis"]).alignment = WRAP
PC["rd_subsidy"] = f"Parameters!$G${r}"
widths(wsP, {"A": 18, "B": 10, "C": 48, "D": 13, "E": 8, "F": 8, "G": 12, "H": 90})

# ============================================================================ Calibration (live steady state)
wsC = sheet("Calibration", "Calibration: steady state matched to Italy 2019 (live formulas)",
            "GDP_ss = 1, WH_ss = 1, A_ss = A* = 1, N = 1. Column C: Python value; D: difference (should be ~0).")
header(wsC, 4, ["item", "Excel (live)", "Python", "diff", "formula in words"])
CC: dict = {}
p = PC
g19 = lambda s: DCELL[(s, 2019)]
rows = [
    ("r", f"=1/{p['beta']}-1", DER["rstar"], "r* = 1/beta - 1"),
    ("rd_bes", f"={g19('GERD_BES_MEUR')}/{g19('GDP_CP_MEUR')}", RES["targets"]["rd_bes"], "BERD / GDP 2019"),
    ("rd_pub", f"=({g19('GERD_GOV_MEUR')}+{g19('GERD_HES_MEUR')}+{g19('GERD_PNP_MEUR')})/{g19('GDP_CP_MEUR')}", RES["targets"]["rd_pub"], "(GOVERD + HERD + PNP) / GDP 2019"),
    ("debt", f"={g19('GOV_DEBT_PC_GDP')}/100", RES["targets"]["debt"], "Debt / GDP 2019"),
    ("ig", f"={g19('GOV_GFCF_PC_GDP')}/100", RES["targets"]["ig"], "Public investment / GDP 2019"),
    ("gc_goods", f"={g19('GOV_CONS_PC_GDP')}/100-({g19('GERD_GOV_MEUR')}+{g19('GERD_HES_MEUR')})/{g19('GDP_CP_MEUR')}", RES["targets"]["gc_goods"], "Gov. consumption minus public R&D (counted in GERD)"),
    ("tert", f"={g19('EMP_TERTIARY_THS')}/{g19('EMP_TOTAL_THS')}", RES["targets"]["tert_share"], "Tertiary-educated share of employment"),
    ("sigma_H", f"=tert*{p['wage_premium_H']}/(tert*{p['wage_premium_H']}+1-tert)", DER["sigma_H"], "High-skilled share of the labour bill in final goods"),
    ("WH", "=1", SS["WH"], "normalisation"), ("A", "=1", SS["A"], "normalisation"), ("Bf", "=0", SS["Bf"], "zero net foreign assets"),
    ("LRDx", "=0", SS["LRDx"], "no co-financed extra R&D in baseline"), ("EU", "=0", SS["EU"], "no grants in baseline"),
    ("Q", "=1", SS["Q"], "Tobin's Q"),
    ("LRDp", "=rd_bes", SS["LRDp"], "business R&D labour = BERD/GDP (WH = 1)"),
    ("LRDg", "=rd_pub", SS["LRDg"], "public R&D labour"),
    ("GERD", "=LRDp+LRDg", SS["GERD"], ""), ("GDP", "=1", SS["GDP"], "normalisation"),
    ("Y", "=GDP-GERD", SS["Y"], "market output"),
    ("Hy", f"=(1-{p['alpha']})*sigma_H*Y", SS["Hy"], "WH = (1-alpha) sigma Y / Hy"),
    ("H", "=Hy+LRDp+LRDg", SS["H"], ""),
    ("WN", f"=(1-{p['alpha']})*(1-sigma_H)*Y", SS["WN"], ""),
    ("theta_eff", f"=IF({p['public_rd_mapping']}=\"substitute\",{p['theta_g']},0)", DER["theta_eff"], "weight of public research in LR"),
    ("psi_G", f"=IF({p['public_rd_mapping']}=\"complement\",{p['lambda']}*{p['theta_g']}*LRDg/(LRDp+{p['theta_g']}*LRDg),0)", DER["psi_G"], "elasticity of ideas to public knowledge AG"),
    ("LR", "=LRDp+theta_eff*LRDg", SS["LR"], ""),
    ("AG", f"=LRDg/{p['delta_A']}", SS["AG"], ""),
    ("upsilon", f"={p['delta_A']}/LR^{p['lambda']}", DER["upsilon"], "knowledge stock stationary at A = 1"),
    ("s", f"={p['rd_subsidy']}/LRDp", SS["s"], "subsidy rate = 0.16% GDP / business R&D cost"),
    ("PA", f"=(1-s)/(upsilon*{p['lambda']}*LR^({p['lambda']}-1))", SS["PA"], "research FOC"),
    ("mu", f"=PA*(r+{p['delta_A']})/Y", DER["mu"], "patent-rent share of output"),
    ("kappa", f"=mu/{p['chi']}", DER["kappa"], "rent relative to TFP effect (info)"),
    ("K", f"=({p['alpha']}-mu)*Y/(r+{p['delta']})", SS["K"], "capital arbitrage"),
    ("I", f"={p['delta']}*K", SS["I"], ""),
    ("IG", "=ig", SS["IG"], ""), ("KG", f"=IG/{p['delta_G']}", SS["KG"], ""),
    ("Gc", "=gc_goods", SS["Gc"], ""), ("D", "=debt", SS["D"], ""),
    ("T", "=r*D+Gc+IG+WH*LRDg+s*WH*LRDp", SS["T"], "balanced budget"),
    ("NX", "=0", SS["NX"], ""), ("C", "=Y-I-Gc-IG", SS["C"], "goods market"),
    ("CL", f"={p['omega']}*(WH*H+WN-T)", SS["CL"], ""), ("CR", "=C-CL", SS["CR"], ""),
    ("Z", f"=Y/(K^{p['alpha']}*(Hy^sigma_H)^(1-{p['alpha']})*KG^{p['eta_G']})", DER["Z"], "TFP constant"),
    ("TFP", f"=Z*KG^{p['eta_G']}", SS["TFP"], ""),
]
r = 5
for name, f, pyv, words in rows:
    CC[name] = f"$B${r}"
    r += 1
r = 5
import re
for name, f, pyv, words in rows:
    expr = f
    for nm in sorted(CC, key=len, reverse=True):  # replace names by cells
        expr = re.sub(rf"(?<![A-Za-z_$!]){re.escape(nm)}(?![A-Za-z_0-9(])", CC[nm], expr)
    wsC.cell(r, 1, name)
    c = put(wsC, f"B{r}", expr, BLACK, fmt="0.000000")
    if expr in ("=1", "=0"):
        c.font = BLUE
    put(wsC, f"C{r}", float(pyv), BLUE, fmt="0.000000")
    put(wsC, f"D{r}", f"=B{r}-C{r}", BLACK, fmt="0.0E+00")
    wsC.cell(r, 5, words)
    r += 1
CCA = {k: f"Calibration!{v}" for k, v in CC.items()}
widths(wsC, {"A": 12, "B": 14, "C": 14, "D": 10, "E": 60})

# ============================================================================ Shock
wsS = sheet("Shock", "Shock: additional R&D (EUR m) -> % of GDP by instrument and year",
            "Source: repo branch m4c2-aggregate-quantification-v0-1 (commit 7bcd2c5). Only additional R&D performed enters the model.")
sy = RES["shock"]["years"]
header(wsS, 4, ["row", "item"] + [str(y) for y in sy] + ["total"])
v01 = {(int(rw["year"]), rw["scenario"]): float(rw["estimated_additional_rd_eur_mn"])
       for rw in NS["read_csv"](ROOT / CFG["inputs"]["shock_annual_v01"])}
v02c = {int(rw["year"]): float(rw["estimated_additional_rd_eur_mn"])
        for rw in NS["read_csv"](ROOT / CFG["inputs"]["shock_annual_v02"]) if rw["scenario"] == "central"}
ycol = {y: CL(3 + i) for i, y in enumerate(sy)}
tcol = CL(3 + len(sy))
SR: dict = {}


def srow(r, key, label, vals, font=None, fmt="#,##0.0", fill=None, comment=None):
    wsS.cell(r, 1, key); wsS.cell(r, 2, label)
    for y in sy:
        put(wsS, f"{ycol[y]}{r}", vals(y), font, fill, fmt, comment)
    put(wsS, f"{tcol}{r}", f"=SUM({ycol[sy[0]]}{r}:{ycol[sy[-1]]}{r})", BLACK, fmt=fmt)
    SR[key] = r


r = 5
for sc in ("low", "central", "high"):
    srow(r, f"v01_{sc}", f"M4C2 v0.1 additional R&D, {sc} (EUR m)", lambda y, sc=sc: v01[(y, sc)], BLUE,
         comment="m4c2_rd_annual_shock_v0_1.csv")
    r += 1
srow(r, "v02_central", "PNRR v0.2 additional R&D, central (EUR m)", lambda y: v02c[y], BLUE, comment="pnrr_rd_annual_shock_v0_2.csv")
r += 2
ext = CFG["shock_rules"]["v02_extension_totals"]
prv = CFG["shock_rules"]["private_cofinancing_additional"]
wsS.cell(r, 2, "v0.2 extension total (EUR m): low / central / high"); EXT = {}
for j, sc in enumerate(("low", "central", "high")):
    put(wsS, f"{CL(3 + j)}{r}", ext[sc], BLUE, comment=ext["basis"]); EXT[sc] = f"${CL(3 + j)}${r}"
r += 1
wsS.cell(r, 2, "Private co-financing additional R&D (EUR m): low / central / high"); PRV = {}
for j, sc in enumerate(("low", "central", "high")):
    put(wsS, f"{CL(3 + j)}{r}", prv[sc], BLUE, comment=prv["basis"]); PRV[sc] = f"${CL(3 + j)}${r}"
r += 2
for sc in ("low", "central", "high"):
    if sc == "central":
        srow(r, "v02_central_used", "v0.2 additional R&D used, central", lambda y: f"={ycol[y]}{SR['v02_central']}", BLACK)
    else:
        srow(r, f"v02_{sc}_used", f"v0.2 additional R&D used, {sc} (derived)",
             lambda y, sc=sc: f"={ycol[y]}{SR['v01_' + sc]}+({ycol[y]}{SR['v02_central']}-{ycol[y]}{SR['v01_central']})*{EXT[sc]}/{EXT['central']}",
             BLACK, comment=CFG["shock_rules"]["annual_low_high_rule"])
    r += 1
wsS.cell(r, 2, "Private share of additional R&D: low / central / high"); PSH = {}
for j, sc in enumerate(("low", "central", "high")):
    key = "v02_central_used" if sc == "central" else f"v02_{sc}_used"
    put(wsS, f"{CL(3 + j)}{r}", f"={PRV[sc]}/${tcol}${SR[key]}", BLACK, fmt="0.0%"); PSH[sc] = f"${CL(3 + j)}${r}"
r += 2


def gdp_val(y):
    if ("GDP_CP_MEUR", y) in DCELL:
        return f"={DCELL[('GDP_CP_MEUR', y)]}"
    return f"={DCELL[('GDP_CP_MEUR', 2025)]}^2/{DCELL[('GDP_CP_MEUR', 2024)]}"


srow(r, "gdp", "Nominal GDP (EUR m); 2026 = 2025 x growth 2025 (assumption)", gdp_val, None, "#,##0")
r += 2
for sc in ("low", "central", "high"):
    key = "v02_central_used" if sc == "central" else f"v02_{sc}_used"
    srow(r, f"G_{sc}", f"G_RD, {sc} (% of GDP)", lambda y, key=key, sc=sc: f"={ycol[y]}{SR[key]}*(1-{PSH[sc]})/{ycol[y]}${SR['gdp']}*100", BLACK, "0.0000")
    r += 1
    srow(r, f"X_{sc}", f"PRIV_RD, {sc} (% of GDP)", lambda y, key=key, sc=sc: f"={ycol[y]}{SR[key]}*{PSH[sc]}/{ycol[y]}${SR['gdp']}*100", BLACK, "0.0000")
    r += 1
r += 1
wsS.cell(r, 2, "SCENARIO SELECTOR (low / central / high)").font = BOLD
put(wsS, f"C{r}", "central", BLUE, YELLOW, comment="Type low, central or high. Check sheet compares with Python at central.")
SEL = f"Shock!$C${r}"
r += 2
# instrument matrix, years 2021..2050+J
EY = list(range(YEARS[0], YEARS[-1] + J + 1))
ecol = {y: CL(3 + i) for i, y in enumerate(EY)}
header(wsS, r, ["route", "instrument (fraction of baseline GDP)"] + [str(y) for y in EY])
r += 1
ROUTES = ["TOTAL", "G_ONLY", "PRIV_ONLY", "MAPB"]
ER: dict = {}
for route in ROUTES:
    for k, ins in enumerate(INSTR):
        wsS.cell(r, 1, route); wsS.cell(r, 2, ins)
        for y in EY:
            ref = f"{ecol[y]}{r}"
            if y in sy and ins in ("G_RD", "PRIV_RD", "IG"):
                gsel = f"IF({SEL}=\"low\",{ycol[y]}{SR['G_low']},IF({SEL}=\"high\",{ycol[y]}{SR['G_high']},{ycol[y]}{SR['G_central']}))/100"
                xsel = f"IF({SEL}=\"low\",{ycol[y]}{SR['X_low']},IF({SEL}=\"high\",{ycol[y]}{SR['X_high']},{ycol[y]}{SR['X_central']}))/100"
                if route == "TOTAL" and ins == "G_RD":
                    put(wsS, ref, "=" + gsel, BLACK, fmt="0.000000")
                elif route == "TOTAL" and ins == "PRIV_RD":
                    put(wsS, ref, "=" + xsel, BLACK, fmt="0.000000")
                elif route == "G_ONLY" and ins == "G_RD":
                    put(wsS, ref, f"={ecol[y]}{ER[('TOTAL', 'G_RD')]}", BLACK, fmt="0.000000")
                elif route == "PRIV_ONLY" and ins == "PRIV_RD":
                    put(wsS, ref, f"={ecol[y]}{ER[('TOTAL', 'PRIV_RD')]}", BLACK, fmt="0.000000")
                elif route == "MAPB" and ins == "IG":
                    put(wsS, ref, f"={ecol[y]}{ER[('TOTAL', 'G_RD')]}+{ecol[y]}{ER[('TOTAL', 'PRIV_RD')]}", BLACK, fmt="0.000000")
                else:
                    put(wsS, ref, 0, BLUE, fmt="0.000000")
            elif route == "TOTAL":
                put(wsS, ref, 0, BLUE, fmt="0.000000")
            else:
                src = {"G_ONLY": "G_RD", "PRIV_ONLY": "PRIV_RD"}.get(route)
                if src == ins:
                    put(wsS, ref, f"={ecol[y]}{ER[('TOTAL', ins)]}", BLACK, fmt="0.000000")
                elif route == "MAPB" and ins == "IG":
                    put(wsS, ref, f"={ecol[y]}{ER[('TOTAL', 'G_RD')]}+{ecol[y]}{ER[('TOTAL', 'PRIV_RD')]}", BLACK, fmt="0.000000")
                else:
                    put(wsS, ref, 0, BLUE, fmt="0.000000")
        ER[(route, ins)] = r
        r += 1
widths(wsS, {"A": 14, "B": 58})

# ============================================================================ Solution (inputs from Python)
wsX = sheet("Solution", f"Solution of the linear rational-expectations model (Python run {RUN_DATE}) - INPUT BLOCK",
            "x(t) = P x(t-1) + sum_j Theta_j e(t+j). Excel cannot solve F P^2 + G P + H = 0 live, so P and Theta_j are blue inputs. "
            "x = deviations from steady state in levels (GDP_ss = 1).")
sol = BASE["sol"]
wsX["A4"] = "P (rows: x(t), columns: x(t-1))"; wsX["A4"].font = BOLD
for j, v in enumerate(VARS):
    wsX.cell(5, 3 + j, v).font = BOLD
P0R = 6
for i, v in enumerate(VARS):
    wsX.cell(P0R + i, 2, v).font = BOLD
    for j in range(NV):
        put(wsX, f"{CL(3 + j)}{P0R + i}", float(sol["P"][i, j]), BLUE, fmt="0.0000")
P_RANGE = f"Solution!$C${P0R}:${CL(2 + NV)}${P0R + NV - 1}"
T0R = P0R + NV + 3
wsX.cell(T0R - 2, 1, f"Theta stack [Theta_0 ... Theta_{J}] (columns: lead j x instrument)").font = BOLD
for j in range(J + 1):
    for k, ins in enumerate(INSTR):
        wsX.cell(T0R - 1, 3 + j * NK + k, f"j{j}:{ins}").font = BOLD
for i, v in enumerate(VARS):
    wsX.cell(T0R + i, 2, v).font = BOLD
    for j in range(J + 1):
        for k in range(NK):
            put(wsX, f"{CL(3 + j * NK + k)}{T0R + i}", float(sol["thetas"][j][i, k]), BLUE, fmt="0.0000")
TH_RANGE = f"Solution!$C${T0R}:${CL(2 + (J + 1) * NK)}${T0R + NV - 1}"
TH0_COL = {k: CL(3 + k) for k in range(NK)}
r = T0R + NV + 2
for lab, val in [("Spectral radius of P", sol["rho"]), ("Residual max|F P^2 + G P + H|", sol["resid"]),
                 ("Stable roots (QZ)", sol["n_stable"]), ("Unstable roots (QZ) = forward-looking conditions", sol["n_unstable"]),
                 ("Fitted chi (QUEST-RD benchmark)", P_ACT["chi"])]:
    wsX.cell(r, 1, lab); put(wsX, f"C{r}", float(val), BLUE); r += 1
widths(wsX, {"A": 4, "B": 8})

# ============================================================================ Simulation (live MMULT)
wsM = sheet("Simulation", "Simulation: x(t) = MMULT(P, x(t-1)) + MMULT(ThetaStack, [e(t); ...; e(t+5)])  (live)",
            "Four blocks: TOTAL (both instruments), G_ONLY, PRIV_ONLY, MAPB (whole shock as public investment). "
            "Deviations in levels (GDP_ss = 1). Agents know the whole programme from 2021.")
SIMCOL = {y: CL(4 + i) for i, y in enumerate([YEARS[0] - 1] + YEARS)}
BLK: dict = {}
r = 4
for route in ROUTES:
    wsM.cell(r, 1, f"BLOCK {route}").font = Font(bold=True, size=12)
    header(wsM, r + 1, ["", "news stack / variable", "steady state"] + [str(y) for y in [YEARS[0] - 1] + YEARS])
    e0 = r + 2
    for j in range(J + 1):
        for k, ins in enumerate(INSTR):
            rr = e0 + j * NK + k
            wsM.cell(rr, 2, f"e(t+{j}) {ins}")
            put(wsM, f"{SIMCOL[YEARS[0] - 1]}{rr}", 0, BLUE)
            for y in YEARS:
                put(wsM, f"{SIMCOL[y]}{rr}", f"=Shock!{ecol[y + j]}{ER[(route, ins)]}", GREEN, fmt="0.000000")
    x0 = e0 + (J + 1) * NK + 1
    for i, v in enumerate(VARS):
        wsM.cell(x0 + i, 2, v).font = BOLD
        put(wsM, f"C{x0 + i}", f"={CCA[v]}", GREEN, fmt="0.0000")
        put(wsM, f"{SIMCOL[YEARS[0] - 1]}{x0 + i}", 0, BLUE)
    for y in YEARS:
        c, pc = SIMCOL[y], SIMCOL[y - 1]
        rng = f"{c}{x0}:{c}{x0 + NV - 1}"
        wsM[f"{c}{x0}"] = ArrayFormula(rng, f"=MMULT({P_RANGE},{pc}{x0}:{pc}{x0 + NV - 1})+MMULT({TH_RANGE},{c}{e0}:{c}{e0 + (J + 1) * NK - 1})")
        for i in range(NV):
            wsM[f"{c}{x0 + i}"].number_format = "0.000000"
    BLK[route] = x0
    r = x0 + NV + 2
widths(wsM, {"A": 4, "B": 16, "C": 10})


def xref(route, var, y):
    return f"Simulation!${SIMCOL[y]}${BLK[route] + VARS.index(var)}"


def pctf(route, var, y):
    if var in ("r", "Bf", "D", "NX", "EU", "GERD", "T"):
        return f"=100*{xref(route, var, y)}"
    return f"=100*{xref(route, var, y)}/{CCA[var]}"


# ============================================================================ Results by year
wsR = sheet("Results_Year", "Results by year: % deviation from the no-shock baseline (selected scenario, mapping A2)",
            "GERD, D, Bf in percentage points of baseline GDP; r in pp; others % of their steady state. Green fill = main results.")
SHOW = ["GDP", "Y", "TFP", "A", "AG", "LRDp", "LRDg", "H", "WH", "C", "I", "GERD", "D", "Bf", "r"]
header(wsR, 4, ["year"] + SHOW)
for i, y in enumerate(YEARS):
    rr = 5 + i
    wsR.cell(rr, 1, y)
    for j, v in enumerate(SHOW):
        put(wsR, f"{CL(2 + j)}{rr}", pctf("TOTAL", v, y), BLACK, GFILL if v == "GDP" else None, "0.0000")
RY = {y: 5 + i for i, y in enumerate(YEARS)}
ch = LineChart()
ch.title = "GDP effect, % of baseline"
ch.y_axis.title = "%"
ch.x_axis.title = "year"
ch.add_data(Reference(wsR, min_col=2, min_row=4, max_row=4 + len(YEARS)), titles_from_data=True)
ch.set_categories(Reference(wsR, min_col=1, min_row=5, max_row=4 + len(YEARS)))
ch.height, ch.width = 8, 16
wsR.add_chart(ch, "R4")
widths(wsR, {CL(i): 10 for i in range(1, 17)})

# ============================================================================ Results by instrument and mapping
wsI = sheet("Results_Instrument", "Results by instrument and by mapping of public R&D (GDP, % of baseline)",
            "Linearity: TOTAL = G_ONLY + PRIV_ONLY. Mapping A1 needs a different P, so it comes from Python (blue).")
a1key = [k for k in RES["sims"] if k.startswith("central_mapA_")][0]
gA1 = NS["pct"](RES["sims"][a1key], SS, "GDP")
header(wsI, 4, ["year", "TOTAL (A2 complement)", "G_RD contribution", "PRIV_RD contribution", "sum", "TOTAL - sum",
                "Mapping B: public capital (live)", f"Mapping A1 substitute (Python, central)", "A2 surprise shocks (Python, central)"])
gSur = NS["pct"](RES["sims"]["central_surprise"], SS, "GDP")
for i, y in enumerate(YEARS):
    rr = 5 + i
    wsI.cell(rr, 1, y)
    put(wsI, f"B{rr}", pctf("TOTAL", "GDP", y), BLACK, GFILL, "0.0000")
    put(wsI, f"C{rr}", pctf("G_ONLY", "GDP", y), BLACK, fmt="0.0000")
    put(wsI, f"D{rr}", pctf("PRIV_ONLY", "GDP", y), BLACK, fmt="0.0000")
    put(wsI, f"E{rr}", f"=C{rr}+D{rr}", BLACK, fmt="0.0000")
    put(wsI, f"F{rr}", f"=B{rr}-E{rr}", BLACK, fmt="0.0E+00")
    put(wsI, f"G{rr}", pctf("MAPB", "GDP", y), BLACK, fmt="0.0000")
    put(wsI, f"H{rr}", float(gA1[i]), BLUE, fmt="0.0000")
    put(wsI, f"I{rr}", float(gSur[i]), BLUE, fmt="0.0000")
RI = {y: 5 + i for i, y in enumerate(YEARS)}
rr = 5 + len(YEARS) + 1
wsI.cell(rr, 1, "Cumulative 2021-2050 (sum of % GDP)").font = BOLD
for c in "BCDGHI":
    put(wsI, f"{c}{rr}", f"=SUM({c}5:{c}{4 + len(YEARS)})", BLACK, fmt="0.000")
ch = LineChart()
ch.title = "GDP effect by mapping of public R&D"
for col in (2, 7, 8):
    ch.add_data(Reference(wsI, min_col=col, min_row=4, max_row=4 + len(YEARS)), titles_from_data=True)
ch.set_categories(Reference(wsI, min_col=1, min_row=5, max_row=4 + len(YEARS)))
ch.height, ch.width = 8, 16
wsI.add_chart(ch, "K4")
widths(wsI, {"A": 8, **{c: 16 for c in "BCDEFGHI"}})

# ============================================================================ Results by measure
wsE = sheet("Results_Measure", "Results by measure (central shock, by linearity)",
            "GDP effect of a measure = its share of its instrument's additional R&D x the instrument's GDP effect. "
            "Assumes a common timing profile within an instrument (the repo publishes no measure-level annual profile).")
header(wsE, 4, ["measure_id", "measure", "instrument", "additional R&D central (EUR m, repo)", "share in instrument",
                "GDP 2024 (%)", "GDP 2026 (%)", "GDP 2030 (%)", "GDP 2050 (%)", "mapping rule", "source"])
meas = RES["measures"]
n0, n1 = 5, 5 + len(meas) - 1
for i, m in enumerate(meas):
    rr = 5 + i
    wsE.cell(rr, 1, m["measure_id"]); wsE.cell(rr, 2, m["measure_name"]); wsE.cell(rr, 3, m["instrument"])
    put(wsE, f"D{rr}", m["additional_rd_central_eur_mn"], BLUE, fmt="#,##0.0")
    put(wsE, f"E{rr}", f"=D{rr}/SUMIF($C${n0}:$C${n1},C{rr},$D${n0}:$D${n1})", BLACK, fmt="0.0%")
    for col, y in zip("FGHI", (2024, 2026, 2030, 2050)):
        put(wsE, f"{col}{rr}", f"=E{rr}*IF(C{rr}=\"G_RD\",Results_Instrument!$C${RI[y]},Results_Instrument!$D${RI[y]})", BLACK, fmt="0.00000")
    wsE.cell(rr, 10, m["rule"]); wsE.cell(rr, 11, m["source"])
rr = n1 + 2
wsE.cell(rr, 2, "Sum of measure rows (EUR m)"); put(wsE, f"D{rr}", f"=SUM(D{n0}:D{n1})", BLACK, fmt="#,##0.0")
for col in "FGHI":
    put(wsE, f"{col}{rr}", f"=SUM({col}{n0}:{col}{n1})", BLACK, fmt="0.00000")
MEAS_SUM = f"Results_Measure!$D${rr}"
rr += 1
wsE.cell(rr, 2, "Annual profile total used in the model, central (EUR m)")
put(wsE, f"D{rr}", f"=Shock!${tcol}${SR['v02_central_used']}", GREEN, fmt="#,##0.0")
MEAS_MODEL = f"Results_Measure!$D${rr}"
rr += 1
wsE.cell(rr, 2, "Difference: measure rows minus annual profile (open point OP-5)")
put(wsE, f"D{rr}", f"={MEAS_SUM}-{MEAS_MODEL}", BLACK, fmt="#,##0.0")
widths(wsE, {"A": 30, "B": 52, "C": 9, "D": 14, "E": 10, "F": 11, "G": 11, "H": 11, "I": 11, "J": 60, "K": 40})

# ============================================================================ Multipliers (live IRFs)
wsF = sheet("Multipliers", "Multipliers by instrument: GDP response to a one-year shock of 0.1% of GDP (live)",
            "IRF(0) = Theta_0 x e ; IRF(h) = MMULT(P, IRF(h-1)). GDP % per 0.1% of GDP spent.")
put(wsF, "B3", 0.001, BLUE, comment="Shock size: 0.1% of baseline GDP")
wsF["A3"] = "shock size"
HH = 30
IRB: dict = {}
r = 6
for k, ins in enumerate(INSTR):
    wsF.cell(r, 1, f"IRF block {ins}").font = BOLD
    header(wsF, r + 1, ["", "variable"] + [f"h{h}" for h in range(HH)])
    x0 = r + 2
    for i, v in enumerate(VARS):
        wsF.cell(x0 + i, 2, v)
        put(wsF, f"C{x0 + i}", f"=Solution!${TH0_COL[k]}${T0R + i}*$B$3", BLACK, fmt="0.000000")
    for h in range(1, HH):
        c, pc = CL(3 + h), CL(2 + h)
        wsF[f"{c}{x0}"] = ArrayFormula(f"{c}{x0}:{c}{x0 + NV - 1}", f"=MMULT({P_RANGE},{pc}{x0}:{pc}{x0 + NV - 1})")
    IRB[ins] = x0
    r = x0 + NV + 2
SUMR = r + 1
wsF.cell(SUMR - 1, 1, "SUMMARY: GDP % per 0.1% of GDP").font = BOLD
header(wsF, SUMR, ["instrument", "impact", "year 2", "year 5", "year 10", "year 20", "year 30", "cumulative 30y"])
for k, ins in enumerate(INSTR):
    rr = SUMR + 1 + k
    wsF.cell(rr, 1, ins)
    gr = IRB[ins] + VARS.index("GDP")
    for j, h in enumerate((0, 1, 4, 9, 19, 29)):
        put(wsF, f"{CL(2 + j)}{rr}", f"=100*{CL(3 + h)}{gr}/{CCA['GDP']}/($B$3*100)", BLACK, GFILL, "0.000")
    put(wsF, f"H{rr}", f"=100*SUM(C{gr}:{CL(2 + HH)}{gr})/{CCA['GDP']}/($B$3*100)", BLACK, GFILL, "0.000")
MULT_ROW = SUMR + 1
widths(wsF, {"A": 16, "B": 10})

# ============================================================================ Sensitivity (Python)
wsT = sheet("Sensitivity", "Sensitivity: one parameter at a time, central shock (Python results, blue)",
            "Each row re-calibrates and re-solves the model. eta_G rows use mapping B (shock as public investment).")
header(wsT, 4, ["parameter", "case", "value", "GDP 2026 (%)", "GDP 2030 (%)", "GDP 2050 (%)", "peak (%)", "note"])
for i, s_ in enumerate(RES["sensitivity"]):
    rr = 5 + i
    wsT.cell(rr, 1, s_["parameter"]); wsT.cell(rr, 2, s_["case"])
    for col, key in zip("CDEFG", ("value", "gdp_2026", "gdp_2030", "gdp_2050", "peak")):
        put(wsT, f"{col}{rr}", s_[key] if isinstance(s_[key], str) else float(s_[key]), BLUE, fmt="0.00000")
    wsT.cell(rr, 8, s_["note"])
rr = 5 + len(RES["sensitivity"]) + 1
wsT.cell(rr, 1, "Shock scenarios (central parameters)").font = BOLD
for j, sc in enumerate(("low", "central", "high")):
    g = NS["pct"](RES["sims"][sc], SS, "GDP")
    wsT.cell(rr + 1 + j, 1, sc)
    for col, y in zip("DEF", (2026, 2030, 2050)):
        put(wsT, f"{col}{rr + 1 + j}", float(g[YEARS.index(y)]), BLUE, fmt="0.00000")
    put(wsT, f"G{rr + 1 + j}", float(g.max()), BLUE, fmt="0.00000")
widths(wsT, {"A": 16, "H": 30})

# ============================================================================ Reconciliation
wsB = sheet("Reconciliation", "Reconciliation: from PNRR allocations to the modelled impulse (central, EUR m)",
            "Values from the repo notes (v0.1 section 1, v0.2 sections 1, 3.4, 4). Only the last line enters the model.")
header(wsB, 4, ["step", "EUR m", "in model?", "source / note"])
rec = [
    ("Public allocation perimeter (M4C2 + M4C1 I4.1 + I3.4 doctoral sub-line)", 8823.4, "no", "v0.2 section 4"),
    ("Observed/modelled public execution base (cumulative)", 5779.2, "no", "v0.2 section 4 (ANVUR snapshots + pro-rata I3.4)"),
    ("Estimated R&D performed, incl. PRIN residual and co-financing", 4200.9, "no", "pnrr_rd_aggregate_scenarios_v0_2.csv, central"),
    ("of which additional R&D (model impulse)", "=Shock!$" + tcol + "$" + str(SR["v02_central_used"]), "YES", "v0.2 annual profile, central"),
    ("Non-additional R&D (deadweight/substitution: no macro effect assumed)", "=B7-B8", "off-model", "Assumption: would have been financed nationally anyway"),
    ("Non-R&D spending in the execution base (infrastructure, training, start-up support)", "=B6-B7", "off-model (approx.)",
     "Approximate: execution base excludes executed co-financing and PRIN residual; could be mapped to IG/GC in a later version (OP-6)"),
]
for i, (lab, val, inm, src) in enumerate(rec):
    rr = 5 + i
    wsB.cell(rr, 1, lab).alignment = WRAP
    put(wsB, f"B{rr}", val, None, GFILL if inm == "YES" else None, "#,##0.0")
    wsB.cell(rr, 3, inm); wsB.cell(rr, 4, src)
rr = 5 + len(rec) + 1
wsB.cell(rr, 1, "Split of the impulse by instrument (central)").font = BOLD
wsB.cell(rr + 1, 1, "G_RD (public purchase of research labour)")
put(wsB, f"B{rr + 1}", f"=B8*(1-Shock!{PSH['central']})", BLACK, fmt="#,##0.0")
wsB.cell(rr + 2, 1, "PRIV_RD (private co-financed R&D, no fiscal cost)")
put(wsB, f"B{rr + 2}", f"=B8*Shock!{PSH['central']}", BLACK, fmt="#,##0.0")
widths(wsB, {"A": 70, "B": 12, "C": 18, "D": 80})

# ============================================================================ Measure mapping (process)
wsG = sheet("Measure_Mapping", "Process: how each measure is coded to a model instrument",
            "Rule-based coding by script (no agent coding: the repo already classifies the measures). Ambiguities are open points.")
steps = [
    ("1", "Start from the repo bridge: execution x R&D relevance x additionality per measure (v0.1, v0.2)."),
    ("2", "Public research programmes (PRIN, PNR, partnerships, centres, ecosystems, infrastructures, PhDs, recruitment) -> G_RD: "
          "public purchase of research labour performed by universities/PROs (HERD/GOVERD)."),
    ("3", "Additional R&D financed by private/other co-financing (I1.3-I1.5 cost gaps, ITEC, I3.3 enterprise PhD share) -> PRIV_RD: "
          "extra research labour with no fiscal cost."),
    ("4", "Nothing is mapped to the R&D subsidy s_RD: no business R&D tax credit or grant is in the v0.2 perimeter (MIMIT measures are a separate workstream)."),
    ("5", "Not settled by sources (open points): share of public funds performed by firms inside partnerships/centres/ecosystems (would be s_RD-like); "
          "legal nature of the I1.3-I1.5 cost gaps."),
    ("6", "Verifier: not run. No row needed judgement under the rules above; the open points are put to Marco instead."),
]
for i, (n_, t_) in enumerate(steps):
    wsG.cell(4 + i, 1, n_); wsG.cell(4 + i, 2, t_).alignment = WRAP
r0 = 4 + len(steps) + 1
header(wsG, r0, ["measure_id", "measure", "instrument", "additional R&D central (EUR m)", "coding reasoning (rule)", "coded by", "verifier verdict"])
for i, m in enumerate(meas):
    rr = r0 + 1 + i
    wsG.cell(rr, 1, m["measure_id"]); wsG.cell(rr, 2, m["measure_name"]); wsG.cell(rr, 3, m["instrument"])
    put(wsG, f"D{rr}", m["additional_rd_central_eur_mn"], BLUE, fmt="#,##0.0")
    wsG.cell(rr, 5, m["rule"]); wsG.cell(rr, 6, "script rule"); wsG.cell(rr, 7, "n/a (rule-based)")
widths(wsG, {"A": 30, "B": 70, "C": 10, "D": 14, "E": 70, "F": 12, "G": 16})

# ============================================================================ Equations
wsQ = sheet("Equations", "Equations of the teaching core and where they live in the workbook",
            "Nonlinear equations below; linearised numerically in Python (F, G, H, M), solved into P and Theta (Solution sheet).")
header(wsQ, 4, ["#", "block", "equation", "variable row in Simulation (TOTAL block)", "steady state cell"])
for i, (blk, eq) in enumerate(EQ_TEXT):
    rr = 5 + i
    v = VARS[i]
    wsQ.cell(rr, 1, i + 1); wsQ.cell(rr, 2, blk); wsQ.cell(rr, 3, eq)
    wsQ.cell(rr, 4, f"Simulation!row {BLK['TOTAL'] + i} ({v})")
    wsQ.cell(rr, 5, f"{CCA.get(v, '')}")
widths(wsQ, {"A": 4, "B": 40, "C": 110, "D": 30, "E": 22})

# ============================================================================ Check
wsK = sheet("Check", "Check: workbook vs Python at the shipped parameters (selected scenario must be 'central')",
            "All differences should be about 0. The error scan counts cells with Excel errors in the main sheets.")
header(wsK, 4, ["check", "workbook", "Python", "difference", "status"])
gc = RES["gdp_central"]
r = 5
for y in YEARS:
    wsK.cell(r, 1, f"GDP % central {y}")
    put(wsK, f"B{r}", f"=Results_Year!$B${RY[y]}", GREEN, fmt="0.000000")
    put(wsK, f"C{r}", float(gc[YEARS.index(y)]), BLUE, fmt="0.000000")
    put(wsK, f"D{r}", f"=B{r}-C{r}", BLACK, fmt="0.0E+00")
    put(wsK, f"E{r}", f"=IF(ABS(D{r})<1E-8,\"OK\",\"CHECK\")", BLACK)
    r += 1
gB = NS["pct"](RES["sims"]["central_mapB_IG"], SS, "GDP")
for y in (2026, 2050):
    wsK.cell(r, 1, f"GDP % mapping B {y}")
    put(wsK, f"B{r}", f"=Results_Instrument!$G${RI[y]}", GREEN, fmt="0.000000")
    put(wsK, f"C{r}", float(gB[YEARS.index(y)]), BLUE, fmt="0.000000")
    put(wsK, f"D{r}", f"=B{r}-C{r}", BLACK, fmt="0.0E+00")
    put(wsK, f"E{r}", f"=IF(ABS(D{r})<1E-8,\"OK\",\"CHECK\")", BLACK)
    r += 1
for k, ins in enumerate(INSTR):
    wsK.cell(r, 1, f"Multiplier impact {ins}")
    put(wsK, f"B{r}", f"=Multipliers!$B${MULT_ROW + k}", GREEN, fmt="0.000000")
    put(wsK, f"C{r}", float(RES["multipliers"][ins]["impact"]), BLUE, fmt="0.000000")
    put(wsK, f"D{r}", f"=B{r}-C{r}", BLACK, fmt="0.0E+00")
    put(wsK, f"E{r}", f"=IF(ABS(D{r})<1E-6,\"OK\",\"CHECK\")", BLACK)
    r += 1
wsK.cell(r, 1, "Max |steady state Excel - Python| (Calibration col D)")
put(wsK, f"B{r}", f"=SUMPRODUCT(MAX(ABS(Calibration!D5:D{4 + len(rows)})))", BLACK, fmt="0.0E+00")
put(wsK, f"E{r}", f"=IF(B{r}<1E-9,\"OK\",\"CHECK\")", BLACK)
r += 1
wsK.cell(r, 1, "Linearity: max |TOTAL - (G_RD + PRIV_RD)|")
put(wsK, f"B{r}", f"=SUMPRODUCT(MAX(ABS(Results_Instrument!F5:F{4 + len(YEARS)})))", BLACK, fmt="0.0E+00")
put(wsK, f"E{r}", f"=IF(B{r}<1E-10,\"OK\",\"CHECK\")", BLACK)
r += 1
wsK.cell(r, 1, "Shock total central (EUR m) vs Python")
put(wsK, f"B{r}", f"=Shock!${tcol}${SR['v02_central_used']}", GREEN, fmt="#,##0.000")
put(wsK, f"C{r}", RES["shock"]["totals"]["central"], BLUE, fmt="#,##0.000")
put(wsK, f"D{r}", f"=B{r}-C{r}", BLACK, fmt="0.0E+00")
put(wsK, f"E{r}", f"=IF(ABS(D{r})<1E-6,\"OK\",\"CHECK\")", BLACK)
r += 1
wsK.cell(r, 1, "Python: stacked perfect-foresight vs recursive news solution (max abs)")
put(wsK, f"C{r}", RES["check_stacked"], BLUE, fmt="0.0E+00")
put(wsK, f"E{r}", f"=IF(C{r}<1E-8,\"OK\",\"CHECK\")", BLACK)
r += 1
wsK.cell(r, 1, "Error scan (cells with errors in result sheets)")
scan = "+".join(f"SUMPRODUCT(--ISERROR({rng}))" for rng in
                ["Results_Year!A1:Q40", "Results_Instrument!A1:I40", "Results_Measure!A1:I40", "Multipliers!A1:H260",
                 "Calibration!A1:D60", "Shock!A1:AN80", f"Simulation!A1:AH{BLK['MAPB'] + NV}"])
put(wsK, f"B{r}", "=" + scan, BLACK)
put(wsK, f"E{r}", f"=IF(B{r}=0,\"OK\",\"CHECK\")", BLACK)
r += 2
wsK.cell(r, 1, "Benchmark: QUEST-RD DP 192 Table 3 (EU, permanent subsidy +0.065% GDP)").font = BOLD
header(wsK, r + 1, ["horizon", "teaching core (Python)", "QUEST-RD published", "difference"])
for i, k in enumerate(("5", "10", "15", "20", "long_run")):
    rr = r + 2 + i
    wsK.cell(rr, 1, k)
    put(wsK, f"B{rr}", float(RES["benchmark"][k]), BLUE, fmt="0.000")
    put(wsK, f"C{rr}", CFG["benchmark"]["published_gdp_pct"][k], BLUE, fmt="0.0")
    put(wsK, f"D{rr}", f"=B{rr}-C{rr}", BLACK, fmt="0.000")
widths(wsK, {"A": 62, "B": 16, "C": 16, "D": 12, "E": 8})

# ============================================================================ Open points
wsO = sheet("Open_Points", "Open points (not settled by the sources; put to Marco)")
OPEN = [
    ("OP-1", "Mapping of public (HERD/GOVERD) R&D", "Central A2 'complement' (public knowledge stock raises business research productivity). Alternatives: A1 'substitute' (QUEST-RD literal), B public capital (MEF/UPB). Results differ in sign and timing after 2026."),
    ("OP-2", "Demand side", "The teaching core has flexible prices: no Keynesian short-run multiplier. QUEST has nominal rigidities and liquidity-constrained households; short-run GDP effects here are a lower bound."),
    ("OP-3", "Performing sector inside partnerships/centres/ecosystems", "Part of public funds may be performed by firms (s_RD-like channel). Not quantified in the repo; all mapped to G_RD."),
    ("OP-4", "Financing closure", "Lump-sum taxes with a debt rule; RRF grant share 37% (pro-rata). Measure-level grant/loan attribution unknown."),
    ("OP-5", "Measure-level vs annual totals", "Measure rows sum to a different total than the published annual profile (v0.1 measure CSV vs v0.1 doc); measure results are normalised shares."),
    ("OP-6", "Non-R&D spending", "Execution not classified as R&D (infrastructure, training, start-ups) is off-model; it could be mapped to IG/GC."),
    ("OP-7", "chi calibration", "chi is fitted to the QUEST-RD EU benchmark (about 0.03), below the empirical R&D-capital elasticities (0.05-0.15). High case 0.10."),
    ("OP-8", "Announcement", "Agents learn the whole programme in 2021 (perfect foresight). Surprise variant shown in Results_Instrument."),
    ("OP-9", "Low/high annual profiles", "Derived here from v0.1 low/high plus scaled v0.2 extensions; the repo publishes only the central v0.2 profile."),
    ("OP-10", "Upgrade path to full QUEST-RD", "Requires the Commission's model files/technical documentation; the shock file by instrument (% GDP, annual) and parameter register are already in the Dynare-ready format."),
]
header(wsO, 3, ["id", "topic", "detail"])
for i, (a_, b_, c_) in enumerate(OPEN):
    wsO.cell(4 + i, 1, a_); wsO.cell(4 + i, 2, b_); wsO.cell(4 + i, 3, c_).alignment = WRAP
widths(wsO, {"A": 7, "B": 40, "C": 120})

# ============================================================================ Diagram
OUT.mkdir(parents=True, exist_ok=True)
PNG = OUT / "quest_rd_teaching_diagram.png"


def box(ax, x, y, w, h, head, body, color="#D9E1F2"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc=color, ec="#333333", lw=1))
    ax.text(x + w / 2, y + h - 0.14, head, ha="center", va="top", fontsize=9.5, weight="bold")
    ax.text(x + w / 2, y + h - 0.45, body, ha="center", va="top", fontsize=8, linespacing=1.25)


def arrow(ax, x0, y0, x1, y1, txt=""):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle="->", lw=1.3, color="#333333"))
    if txt:
        ax.text((x0 + x1) / 2 + 0.1, (y0 + y1) / 2 + 0.06, txt, ha="left", va="bottom", fontsize=8, color="#1F4E79",
                bbox=dict(fc="white", ec="none", pad=0.5))


fig, ax = plt.subplots(figsize=(15.8, 9.2))
ax.set_xlim(0, 15.6); ax.set_ylim(0, 9.2); ax.axis("off")
W, Hh = 3.6, 1.45
B = {
    "meas": (0.3, 7.4, "1 PNRR measures", "M4C2 research + M4C1 PhDs\nallocations, execution\n(Reconciliation)", "#FCE4D6"),
    "bridge": (4.1, 7.4, "2 Bridge (repo v0.2)", "execution x R&D relevance\nx additionality, by year\n(Shock rows 5-15)", "#FCE4D6"),
    "shock": (7.9, 7.4, "3 Shock by instrument", "G_RD, PRIV_RD in % of GDP\n2021-2026, anticipated\n(Shock selector + matrix)", "#FCE4D6"),
    "fisc": (11.7, 7.4, "4 Government", "debt D, taxes T (rule)\nRRF grants EU\n(eq. 19-20, 25)", "#E2EFDA"),
    "pub": (0.3, 4.9, "5 Public research", "LRDg = budget / WH\npublic knowledge AG\n(eq. 9, 31)", "#D9E1F2"),
    "hs": (4.1, 4.9, "6 High-skilled market", "H = Hy + LRDp + LRDg + LRDx\nwage WH: crowding out\n(eq. 11-13)", "#D9E1F2"),
    "bus": (7.9, 4.9, "7 Business R&D", "LRDp: PA x MP = (1-s) WH\npatent value PA\n(eq. 7-8, QUEST eq. 10)", "#D9E1F2"),
    "hh": (11.7, 4.9, "8 Households", "Ricardian CR (Euler)\nliquidity-constrained CL\n(eq. 14-16)", "#E2EFDA"),
    "know": (0.3, 2.4, "9 Knowledge stock A", "A = (1-dA)A + u A^phi AG^psiG LR^lambda\n(eq. 5-6, QUEST eq. 8)", "#FFF2CC"),
    "tfp": (4.1, 2.4, "10 TFP", "Z A^chi KG^etaG\nchi fitted to QUEST benchmark\n(eq. 28)", "#FFF2CC"),
    "y": (7.9, 2.4, "11 Output and GDP", "Y = TFP K^a (Hy^s N^1-s)^1-a\nGDP = Y + R&D at cost\n(eq. 1, 26)", "#C6EFCE"),
    "cap": (11.7, 2.4, "12 Capital and NFA", "K, I, Tobin's Q; Bf, r\n(eq. 2-4, 17-18)", "#E2EFDA"),
    "sol": (4.1, 0.2, "13 Solution and results", "P, Theta (Solution) -> MMULT (Simulation)\n-> Results_Year / Instrument / Measure", "#EDEDED"),
}
for k, (x, y, h, b, col) in B.items():
    box(ax, x, y, W, Hh, h, b, col)
arrow(ax, 3.9, 8.1, 4.1, 8.1); arrow(ax, 7.7, 8.1, 7.9, 8.1); arrow(ax, 11.5, 8.1, 11.7, 8.1, "")
arrow(ax, 9.7, 7.4, 2.1, 6.35, "G_RD"); arrow(ax, 9.7, 7.4, 9.7, 6.35, "PRIV_RD")
arrow(ax, 3.9, 5.6, 4.1, 5.6); arrow(ax, 7.9, 5.6, 7.7, 5.6, "")
arrow(ax, 2.1, 4.9, 2.1, 3.85, "AG"); arrow(ax, 9.7, 4.9, 3.9, 3.6, "LR")
arrow(ax, 3.9, 3.1, 4.1, 3.1); arrow(ax, 7.7, 3.1, 7.9, 3.1)
arrow(ax, 11.7, 3.1, 11.5, 3.1); arrow(ax, 13.5, 4.9, 13.5, 3.85); arrow(ax, 13.5, 7.4, 13.5, 6.35, "T")
arrow(ax, 9.7, 2.4, 7.7, 1.2)
ax.text(0.3, 9.05, "QUEST-RD teaching core: from PNRR R&D measures to GDP (numbers = blocks in the table below the picture)", fontsize=11, weight="bold")
fig.savefig(PNG, dpi=120, bbox_inches="tight")
plt.close(fig)

wsDg = sheet("Diagram", "Diagram: model structure and where each block lives")
img = Image(str(PNG))
img.width, img.height = img.width * 0.62, img.height * 0.62
wsDg.add_image(img, "A3")
tab = [("1", "PNRR measures", "Reconciliation!A5:B10; Measure_Mapping"),
       ("2", "Bridge (repo v0.2)", "Shock!C5:I15 (annual EUR m, derived low/high)"),
       ("3", "Shock by instrument", f"Shock!C{SR['G_low']}:H{SR['X_high']} (% GDP); selector {SEL}; matrix rows {ER[('TOTAL','G_RD')]}+"),
       ("4", "Government", "Equations 19-20, 25; Simulation rows D, T, EU"),
       ("5", "Public research", "Equations 9, 31; Results_Year column LRDg, AG"),
       ("6", "High-skilled market", "Equations 11-13; Results_Year columns H, WH"),
       ("7", "Business R&D", "Equations 7-8; Results_Year column LRDp"),
       ("8", "Households", "Equations 14-16; Results_Year column C"),
       ("9", "Knowledge stock A", "Equations 5-6; Calibration upsilon, psi_G; Results_Year column A"),
       ("10", "TFP", "Equation 28; Parameters chi (fitted)"),
       ("11", "Output and GDP", "Equations 1, 26; Results_Year column GDP (green)"),
       ("12", "Capital and NFA", "Equations 2-4, 17-18"),
       ("13", "Solution and results", "Solution (P, Theta), Simulation (MMULT), Results_*, Multipliers, Check")]
r0 = 40
header(wsDg, r0, ["block", "name", "sheet and cells"])
for i, (a_, b_, c_) in enumerate(tab):
    wsDg.cell(r0 + 1 + i, 1, a_); wsDg.cell(r0 + 1 + i, 2, b_); wsDg.cell(r0 + 1 + i, 3, c_)
widths(wsDg, {"A": 7, "B": 24, "C": 90})

# ============================================================================ README
wsA = wb["Sheet"]
wsA.title = "README"
gpk = max(RES["gdp_central"])
ypk = YEARS[int(np.argmax(RES["gdp_central"]))]
lines = [
    ("QUEST-RD teaching core: macro effect of the PNRR additional R&D shock (Italy)", TITLE),
    (f"Version {CFG['version']} - Python run {RUN_DATE} - status: teaching model, not validated", BOLD),
    ("", None),
    ("Question", BOLD),
    ("What do the additional R&D expenditures attributed to PNRR research measures (repo v0.2: EUR 1,575m central, 2021-2026) do to Italian GDP, "
     "knowledge and high-skilled labour, in a QUEST-RD-style semi-endogenous growth model?", None),
    ("Headline (central)", BOLD),
    (f"GDP peaks at about +{gpk:.4f}% of baseline in {ypk}; it fades after the programme and rises again slowly as the public knowledge stock "
     f"feeds business research (+{RES['gdp_central'][-1]:.4f}% in 2050). Mapping B (R&D treated as public investment, MEF practice) gives larger, more persistent effects.", None),
    ("Reading order", BOLD),
    ("Diagram -> Equations -> Measure_Mapping -> Reconciliation -> Shock -> Data -> Parameters -> Calibration -> Solution -> Simulation -> "
     "Results_Year -> Results_Instrument -> Results_Measure -> Multipliers -> Sensitivity -> Check -> Open_Points", None),
    ("Colour code", BOLD),
    ("Blue font = input (source in a comment or column); black = formula; green = link to another sheet; yellow fill = key assumption; green fill = main result.", None),
    ("Units", BOLD),
    ("Shocks in % of same-year nominal GDP (= 2019 prices with the GDP deflator), applied to baseline GDP = 1. Results: % deviation from the no-shock baseline; "
     "GERD, debt and NFA in pp of GDP. Model is annual, no trend growth (level effects).", None),
    ("Try this", BOLD),
    ("1) Shock!selector: switch central to low/high and watch Results_Year. 2) Shock matrix: put 0.001 in S_RD 2027 (an R&D subsidy of 0.1% of GDP) and compare. "
     "3) Parameters: change alpha or the wage premium and see the steady state move (Calibration); dynamics need a Python re-run. "
     "4) Solution: set Theta_1..Theta_5 to 0 to turn the anticipated programme into yearly surprises.", None),
    ("Status and limits", BOLD),
    ("Flexible prices (no Keynesian demand multiplier); EU calibration of the knowledge block; chi fitted to the QUEST-RD EU benchmark; "
     "public R&D mapping is an assumption (Open_Points). Python: scripts/quest_rd_teaching_core.py + config/quest_rd_teaching_core_v0_1.json "
     "(single source of truth); this workbook is generated by scripts/build_quest_rd_teaching_workbook.py.", None),
]
for i, (t_, f_) in enumerate(lines):
    c = wsA.cell(1 + i, 1, t_)
    c.alignment = Alignment(wrap_text=True, vertical="top")
    if f_:
        c.font = f_
wsA.column_dimensions["A"].width = 150

order = ["README", "Diagram", "Equations", "Measure_Mapping", "Reconciliation", "Shock", "Data", "Parameters", "Calibration",
         "Solution", "Simulation", "Results_Year", "Results_Instrument", "Results_Measure", "Multipliers", "Sensitivity",
         "Check", "Open_Points"]
wb._sheets = [wb[n] for n in order]
wb.save(XLSX)
print(f"wrote {XLSX}")

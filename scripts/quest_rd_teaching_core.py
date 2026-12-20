#!/usr/bin/env python3
"""QUEST-RD teaching core: a small annual semi-endogenous growth model in the spirit of
QUEST-RD (Pfeiffer, Varga and in 't Veld 2023/2024), used to evaluate the PNRR R&D shock.

Single source of truth: this script + config/quest_rd_teaching_core_v0_1.json.
The teaching workbook script re-runs this file with runpy and reads `run()`.

Pipeline
  1. shock: additional R&D (EUR m, performance year) -> % of GDP by instrument and year
  2. calibration: steady state matched to Italy 2019 ratios (Eurostat)
  3. linearise (numerical Jacobians, levels): F x(t+1) + G x(t) + H x(t-1) + M e(t) = 0
  4. solve: P from F P^2 + G P + H = 0 (Rendahl iteration, QZ eigenvalue check)
           anticipated shocks: x(t) = P x(t-1) + sum_j Theta_j e(t+j), Theta_j = (K F)^j K M,
           K = -(F P + G)^-1
  5. effects by scenario, instrument, measure; checks (stacked solution, benchmark).

All variables are levels in units of baseline GDP (GDP_ss = 1) unless stated.
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import numpy as np
from scipy.linalg import ordqz
from scipy.optimize import minimize_scalar
from scipy.sparse import lil_matrix
from scipy.sparse.linalg import spsolve

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config" / "quest_rd_teaching_core_v0_1.json"
OUTDIR = ROOT / "outputs" / "quest_rd_teaching"

VARS = ["Y", "K", "I", "Q", "A", "LR", "LRDp", "LRDg", "LRDx", "Hy", "H", "WH", "PA",
        "CR", "CL", "C", "r", "Bf", "D", "T", "KG", "IG", "Gc", "s", "EU", "GDP", "WN",
        "TFP", "GERD", "NX", "AG"]
VAR_DESC = {
    "Y": "Market (final-goods) output", "K": "Private capital stock (end of year)",
    "I": "Private investment", "Q": "Tobin's Q", "A": "Domestic knowledge stock (end of year)",
    "LR": "Effective research labour", "LRDp": "Business R&D labour (market-financed)",
    "LRDg": "Public R&D labour (HERD+GOVERD+PNP)", "LRDx": "Privately co-financed extra R&D labour",
    "Hy": "High-skilled labour in final-goods production", "H": "High-skilled labour supply",
    "WH": "High-skilled wage", "PA": "Value of a unit of knowledge (patent)",
    "CR": "Consumption, Ricardian households", "CL": "Consumption, liquidity-constrained households",
    "C": "Private consumption", "r": "Real interest rate", "Bf": "Net foreign assets",
    "D": "Government debt", "T": "Lump-sum taxes", "KG": "Public capital stock",
    "IG": "Public investment", "Gc": "Government consumption of goods", "s": "R&D wage-subsidy rate",
    "EU": "RRF grant inflow", "GDP": "GDP (market output + R&D output at cost)",
    "WN": "Low/medium-skilled wage", "TFP": "TFP index (A and public capital)",
    "GERD": "R&D expenditure (all performers)", "NX": "Net exports (goods)",
    "AG": "Public knowledge stock (from public research)"}
IDX = {v: i for i, v in enumerate(VARS)}
INSTR = ["G_RD", "PRIV_RD", "S_RD", "IG", "GC"]
N_FIXED = 1.0  # low/medium-skilled labour, fixed supply


# ----------------------------------------------------------------------------- inputs
def load_config() -> dict:
    return json.loads(CONFIG.read_text(encoding="utf-8"))


def read_csv(path: Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def load_data(cfg: dict) -> dict:
    rows = read_csv(ROOT / cfg["inputs"]["calibration_data"])
    data: dict = {}
    for r in rows:
        if r["value"] != "":
            data.setdefault(r["series_id"], {})[int(r["year"])] = float(r["value"])
    meta = {r["series_id"]: (r["dataset"], r["dataset_updated"], r["source_url"], r["description"], r["unit"])
            for r in rows}
    return {"series": data, "meta": meta}


def calibration_targets(cfg: dict, data: dict) -> dict:
    s = data["series"]
    y = cfg["base_year"]
    gdp = s["GDP_CP_MEUR"][y]
    t = {
        "gdp_meur_2019": gdp,
        "rd_bes": s["GERD_BES_MEUR"][y] / gdp,
        "rd_gov": s["GERD_GOV_MEUR"][y] / gdp,
        "rd_hes": s["GERD_HES_MEUR"][y] / gdp,
        "rd_pnp": s["GERD_PNP_MEUR"][y] / gdp,
        "debt": s["GOV_DEBT_PC_GDP"][y] / 100,
        "ig": s["GOV_GFCF_PC_GDP"][y] / 100,
        "gcons": s["GOV_CONS_PC_GDP"][y] / 100,
        "tert_share": s["EMP_TERTIARY_THS"][y] / s["EMP_TOTAL_THS"][y],
        "rd_subsidy": cfg["calibration_targets"]["rd_subsidy_gdp"]["value"],
    }
    t["rd_pub"] = t["rd_gov"] + t["rd_hes"] + t["rd_pnp"]
    t["gc_goods"] = t["gcons"] - t["rd_gov"] - t["rd_hes"]
    return t


def params(cfg: dict, case: str = "central", overrides: dict | None = None) -> dict:
    p = {k: v[case] for k, v in cfg["parameters"].items()}
    p["public_rd_mapping"] = cfg["public_rd_mapping"]["central"]
    p.update(overrides or {})
    return p


# ----------------------------------------------------------------------------- steady state
def steady_state(p: dict, t: dict) -> tuple[dict, dict]:
    """Analytical steady state (GDP_ss = 1, WH_ss = 1, A_ss = A* = 1, N = 1)."""
    a, chi, lam = p["alpha"], p["chi"], p["lambda"]
    r = 1 / p["beta"] - 1
    sig = t["tert_share"] * p["wage_premium_H"] / (t["tert_share"] * p["wage_premium_H"] + 1 - t["tert_share"])
    ss = {"WH": 1.0, "A": 1.0, "r": r, "Bf": 0.0, "LRDx": 0.0, "EU": 0.0, "Q": 1.0}
    ss["LRDp"] = t["rd_bes"]
    ss["LRDg"] = t["rd_pub"]
    ss["GERD"] = ss["LRDp"] + ss["LRDg"]
    ss["GDP"] = 1.0
    ss["Y"] = 1.0 - ss["GERD"]
    ss["Hy"] = (1 - a) * sig * ss["Y"]
    ss["H"] = ss["Hy"] + ss["LRDp"] + ss["LRDg"]
    ss["WN"] = (1 - a) * (1 - sig) * ss["Y"] / N_FIXED
    mapping = p["public_rd_mapping"]
    theta_ref = p["theta_g"]
    if mapping == "substitute":   # QUEST-RD literal: public researchers add to the R&D labour input
        theta_eff, psi_G = theta_ref, 0.0
    elif mapping == "complement":  # public knowledge stock raises the productivity of business research
        theta_eff = 0.0
        psi_G = lam * theta_ref * ss["LRDg"] / (ss["LRDp"] + theta_ref * ss["LRDg"])
    else:
        raise ValueError(f"unknown public_rd_mapping {mapping}")
    ss["LR"] = ss["LRDp"] + theta_eff * ss["LRDg"]
    ss["AG"] = ss["LRDg"] / p["delta_A"]
    ups = p["delta_A"] / ss["LR"] ** lam
    ss["s"] = t["rd_subsidy"] / ss["LRDp"]
    # research FOC: PA * ups*lam*LR^(lam-1) = (1-s)*WH ; PA = kappa*chi*Y/(r+delta_A)
    ss["PA"] = (1 - ss["s"]) / (ups * lam * ss["LR"] ** (lam - 1))
    mu = ss["PA"] * (r + p["delta_A"]) / ss["Y"]  # patent-rent share of market output
    kappa = mu / chi  # private rent relative to the TFP effect (can exceed 1: QUEST rents come from markups)
    ss["K"] = (a - mu) * ss["Y"] / (r + p["delta"])
    ss["I"] = p["delta"] * ss["K"]
    ss["IG"] = t["ig"]
    ss["KG"] = ss["IG"] / p["delta_G"]
    ss["Gc"] = t["gc_goods"]
    ss["D"] = t["debt"]
    ss["T"] = r * ss["D"] + ss["Gc"] + ss["IG"] + ss["WH"] * ss["LRDg"] + ss["s"] * ss["WH"] * ss["LRDp"]
    ss["NX"] = 0.0
    ss["C"] = ss["Y"] - ss["I"] - ss["Gc"] - ss["IG"]
    ss["CL"] = p["omega"] * (ss["WH"] * ss["H"] + ss["WN"] * N_FIXED - ss["T"])
    ss["CR"] = ss["C"] - ss["CL"]
    Z = ss["Y"] / (ss["K"] ** a * (ss["Hy"] ** sig * N_FIXED ** (1 - sig)) ** (1 - a) * ss["KG"] ** p["eta_G"])
    ss["TFP"] = Z * ss["KG"] ** p["eta_G"]
    der = {"sigma_H": sig, "upsilon": ups, "mu": mu, "theta_eff": theta_eff, "psi_G": psi_G, "kappa": kappa, "Z": Z, "rstar": r, "Astar": 1.0}
    if not (0 < mu < a):
        raise ValueError(f"patent-rent share mu={mu:.4f} outside (0, alpha)")
    if ss["CR"] <= 0:
        raise ValueError("Ricardian consumption non-positive in steady state")
    return ss, der


# ----------------------------------------------------------------------------- model equations
def residuals(xm: np.ndarray, x: np.ndarray, xp: np.ndarray, e: np.ndarray,
              p: dict, ss: dict, der: dict) -> np.ndarray:
    """Equilibrium conditions f(x(t-1), x(t), x(t+1), e(t)) = 0 (30 equations)."""
    v = {k: x[i] for k, i in IDX.items()}
    m = {k: xm[i] for k, i in IDX.items()}
    f = {k: xp[i] for k, i in IDX.items()}
    a, chi, lam, sig = p["alpha"], p["chi"], p["lambda"], der["sigma_H"]
    ups, mu, Z = der["upsilon"], der["mu"], der["Z"]
    e_grd, e_px, e_srd, e_ig, e_gc = e
    out = [
        # 1 production (knowledge and capital installed last year)
        v["Y"] - Z * m["A"] ** chi * m["K"] ** a * (v["Hy"] ** sig * N_FIXED ** (1 - sig)) ** (1 - a) * m["KG"] ** p["eta_G"],
        # 2 capital accumulation
        v["K"] - (1 - p["delta"]) * m["K"] - v["I"],
        # 3 investment: Tobin's Q
        v["Q"] - 1 - p["phi_I"] * (v["I"] / m["K"] - p["delta"]),
        # 4 arbitrage on capital (operating surplus net of patent rents)
        v["Q"] * (1 + v["r"]) - (a - mu) * f["Y"] / v["K"] - (1 - p["delta"]) * f["Q"],
        # 5 knowledge production (QUEST-RD eq. 8, A* = 1)
        v["A"] - (1 - p["delta_A"]) * m["A"]
        - ups * m["A"] ** p["phi"] * der["Astar"] ** p["psi"] * (m["AG"] / ss["AG"]) ** der["psi_G"] * v["LR"] ** lam,
        # 6 effective research labour
        v["LR"] - v["LRDp"] - der["theta_eff"] * v["LRDg"] - v["LRDx"],
        # 7 business R&D labour demand (QUEST-RD eq. 10, with subsidy s and quadratic adjustment cost)
        v["PA"] * ups * lam * m["A"] ** p["phi"] * (m["AG"] / ss["AG"]) ** der["psi_G"] * v["LR"] ** (lam - 1)
        - (1 - v["s"]) * v["WH"]
        - p["gamma_R"] * ss["WH"] * ((v["LRDp"] - m["LRDp"]) - (f["LRDp"] - v["LRDp"]) / (1 + v["r"])) / ss["LRDp"],
        # 8 value of knowledge: rents mu*Y/A plus resale value
        v["PA"] * (1 + v["r"]) - mu * f["Y"] / v["A"] - (1 - p["delta_A"]) * f["PA"],
        # 9 public R&D: fixed euro budget (baseline + shock) buys labour at the market wage
        v["WH"] * v["LRDg"] - ss["WH"] * ss["LRDg"] - e_grd,
        # 10 privately co-financed extra R&D labour
        v["WH"] * v["LRDx"] - e_px,
        # 11 high-skilled labour demand in final goods
        v["WH"] - (1 - a) * sig * v["Y"] / v["Hy"],
        # 12 high-skilled market clearing
        v["H"] - v["Hy"] - v["LRDp"] - v["LRDg"] - v["LRDx"],
        # 13 high-skilled labour supply
        v["H"] - ss["H"] * (v["WH"] / ss["WH"]) ** p["eps_H"],
        # 14 Euler equation, Ricardian households
        1 / v["CR"] - p["beta"] * (1 + v["r"]) / f["CR"],
        # 15 liquidity-constrained households consume their net labour income
        v["CL"] - p["omega"] * (v["WH"] * v["H"] + v["WN"] * N_FIXED - v["T"]),
        # 16 total consumption
        v["C"] - v["CR"] - v["CL"],
        # 17 interest rate with premium on net foreign assets
        v["r"] - der["rstar"] + p["psi_f"] * (v["Bf"] - ss["Bf"]),
        # 18 net foreign assets
        v["Bf"] - (1 + m["r"]) * m["Bf"] - v["Y"] + v["C"] + v["I"] + v["Gc"] + v["IG"] - v["EU"],
        # 19 government debt
        v["D"] - (1 + m["r"]) * m["D"] - v["Gc"] - v["IG"] - v["WH"] * v["LRDg"]
        - v["s"] * v["WH"] * v["LRDp"] + v["T"] + v["EU"],
        # 20 fiscal rule
        v["T"] - ss["T"] - p["phi_D"] * (m["D"] - ss["D"]),
        # 21 public capital
        v["KG"] - (1 - p["delta_G"]) * m["KG"] - v["IG"],
        # 22-24 fiscal instruments
        v["IG"] - ss["IG"] - e_ig,
        v["Gc"] - ss["Gc"] - e_gc,
        v["s"] - ss["s"] - e_srd / (ss["WH"] * ss["LRDp"]),
        # 25 RRF grants finance a share of the fiscal cost of the shocks
        v["EU"] - p["eu_share"] * (e_grd + e_srd + e_ig + e_gc),
        # 26 GDP = market output + R&D output valued at cost (ESA 2010 capitalisation)
        v["GDP"] - v["Y"] - v["WH"] * (v["LRDp"] + v["LRDg"] + v["LRDx"]),
        # 27 low/medium-skilled wage
        v["WN"] - (1 - a) * (1 - sig) * v["Y"] / N_FIXED,
        # 28 TFP index
        v["TFP"] - Z * m["A"] ** chi * m["KG"] ** p["eta_G"],
        # 29 R&D expenditure
        v["GERD"] - v["WH"] * (v["LRDp"] + v["LRDg"] + v["LRDx"]),
        # 30 net exports of goods
        v["NX"] - v["Y"] + v["C"] + v["I"] + v["Gc"] + v["IG"],
        # 31 public knowledge stock
        v["AG"] - (1 - p["delta_A"]) * m["AG"] - v["LRDg"],
    ]
    return np.array(out)


EQ_TEXT = [
    ("Production", "Y_t = Z A_{t-1}^chi K_{t-1}^alpha (Hy_t^sigma N^{1-sigma})^{1-alpha} KG_{t-1}^eta_G"),
    ("Capital accumulation", "K_t = (1-delta) K_{t-1} + I_t"),
    ("Tobin's Q", "Q_t = 1 + phi_I (I_t/K_{t-1} - delta)"),
    ("Capital arbitrage", "Q_t (1+r_t) = (alpha - mu) Y_{t+1}/K_t + (1-delta) Q_{t+1}"),
    ("Knowledge production (QUEST-RD eq. 8, plus public knowledge)", "A_t = (1-delta_A) A_{t-1} + upsilon A_{t-1}^phi A*^psi (AG_{t-1}/AG_ss)^psi_G LR_t^lambda"),
    ("Effective research labour", "LR_t = LRDp_t + theta LRDg_t + LRDx_t   (theta = theta_g if mapping A1 'substitute', 0 if A2 'complement')"),
    ("Business R&D labour demand (QUEST-RD eq. 10)", "PA_t upsilon lambda A_{t-1}^phi (AG_{t-1}/AG_ss)^psi_G LR_t^{lambda-1} = (1-s_t) WH_t + gamma_R WH_ss [(LRDp_t - LRDp_{t-1}) - (LRDp_{t+1} - LRDp_t)/(1+r_t)] / LRDp_ss"),
    ("Value of knowledge", "PA_t (1+r_t) = mu Y_{t+1}/A_t + (1-delta_A) PA_{t+1}"),
    ("Public R&D budget (instrument G_RD)", "WH_t LRDg_t = WH_ss LRDg_ss + e^G_RD_t"),
    ("Private co-financed R&D (instrument PRIV_RD)", "WH_t LRDx_t = e^PRIV_RD_t"),
    ("High-skilled demand", "WH_t = (1-alpha) sigma Y_t / Hy_t"),
    ("High-skilled clearing", "H_t = Hy_t + LRDp_t + LRDg_t + LRDx_t"),
    ("High-skilled supply", "H_t = H_ss (WH_t/WH_ss)^eps_H"),
    ("Euler (Ricardian)", "1/CR_t = beta (1+r_t) / CR_{t+1}"),
    ("Liquidity-constrained consumption", "CL_t = omega (WH_t H_t + WN_t N - T_t)"),
    ("Consumption", "C_t = CR_t + CL_t"),
    ("Interest rate (SOE premium)", "r_t = r* - psi_f (Bf_t - Bf_ss)"),
    ("Net foreign assets", "Bf_t = (1+r_{t-1}) Bf_{t-1} + Y_t - C_t - I_t - Gc_t - IG_t + EU_t"),
    ("Government debt", "D_t = (1+r_{t-1}) D_{t-1} + Gc_t + IG_t + WH_t LRDg_t + s_t WH_t LRDp_t - T_t - EU_t"),
    ("Fiscal rule", "T_t = T_ss + phi_D (D_{t-1} - D_ss)"),
    ("Public capital", "KG_t = (1-delta_G) KG_{t-1} + IG_t"),
    ("Public investment (instrument IG)", "IG_t = IG_ss + e^IG_t"),
    ("Government consumption (instrument GC)", "Gc_t = Gc_ss + e^GC_t"),
    ("R&D subsidy rate (instrument S_RD)", "s_t = s_ss + e^S_RD_t / (WH_ss LRDp_ss)"),
    ("RRF grants", "EU_t = eu (e^G_RD_t + e^S_RD_t + e^IG_t + e^GC_t)"),
    ("GDP", "GDP_t = Y_t + WH_t (LRDp_t + LRDg_t + LRDx_t)"),
    ("Low/medium-skilled wage", "WN_t = (1-alpha)(1-sigma) Y_t / N"),
    ("TFP index", "TFP_t = Z A_{t-1}^chi KG_{t-1}^eta_G"),
    ("R&D expenditure", "GERD_t = WH_t (LRDp_t + LRDg_t + LRDx_t)"),
    ("Net exports", "NX_t = Y_t - C_t - I_t - Gc_t - IG_t"),
    ("Public knowledge stock", "AG_t = (1-delta_A) AG_{t-1} + LRDg_t   (psi_G = lambda theta_g LRDg/(LRDp + theta_g LRDg) in A2, 0 in A1)"),
]


# ----------------------------------------------------------------------------- linearise and solve
def jacobians(p: dict, ss: dict, der: dict) -> tuple[np.ndarray, ...]:
    xs = np.array([ss[v] for v in VARS])
    e0 = np.zeros(len(INSTR))
    base = residuals(xs, xs, xs, e0, p, ss, der)
    if np.max(np.abs(base)) > 1e-10:
        bad = {VARS[i] if i < len(VARS) else i: base[i] for i in np.where(np.abs(base) > 1e-10)[0]}
        raise ValueError(f"steady-state residuals not zero: {bad}")
    n = len(VARS)

    def jac(pos: int, size: int) -> np.ndarray:
        J = np.zeros((n, size))
        for j in range(size):
            args = [xs.copy(), xs.copy(), xs.copy(), e0.copy()]
            h = 1e-6 * max(1.0, abs(args[pos][j]))
            args[pos][j] += h
            up = residuals(*args, p, ss, der)
            args[pos][j] -= 2 * h
            dn = residuals(*args, p, ss, der)
            J[:, j] = (up - dn) / (2 * h)
        return J

    H, G, F, M = jac(0, n), jac(1, n), jac(2, n), jac(3, len(INSTR))
    return F, G, H, M


def solve(F: np.ndarray, G: np.ndarray, H: np.ndarray, M: np.ndarray, leads: int) -> dict:
    n = F.shape[0]
    # P: stable solvent of F P^2 + G P + H = 0 (Rendahl 2017 iteration)
    P = np.zeros((n, n))
    for it in range(20000):
        Pn = -np.linalg.solve(G + F @ P, H)
        if np.max(np.abs(Pn - P)) < 1e-13:
            P = Pn
            break
        P = Pn
    else:
        raise RuntimeError("P iteration did not converge")
    resid = np.max(np.abs(F @ P @ P + G @ P + H))
    rho = max(abs(np.linalg.eigvals(P)))
    # QZ on the companion pencil to check Blanchard-Kahn
    G0 = np.block([[F, np.zeros((n, n))], [np.zeros((n, n)), np.eye(n)]])
    G1 = np.block([[-G, -H], [np.eye(n), np.zeros((n, n))]])
    _, _, alpha, beta, _, _ = ordqz(G1, G0, sort="iuc", output="complex")
    with np.errstate(divide="ignore", invalid="ignore"):
        lam = np.where(np.abs(beta) > 1e-12, np.abs(alpha) / np.abs(beta), np.inf)
    n_stable = int(np.sum(lam < 1 - 1e-9))
    n_unit = int(np.sum(np.abs(lam - 1) < 1e-9))
    if resid > 1e-8 or rho >= 1 or n_unit:
        raise RuntimeError(f"solution check failed: resid={resid}, rho={rho}, unit roots={n_unit}")
    Kmat = -np.linalg.inv(F @ P + G)
    thetas = [Kmat @ M]
    for _ in range(leads):
        thetas.append(Kmat @ F @ thetas[-1])
    return {"P": P, "thetas": thetas, "K": Kmat, "resid": resid, "rho": rho, "n_stable": n_stable,
            "n_unstable": int(np.sum(lam > 1 + 1e-9)), "iterations": it}


def simulate(sol: dict, E: np.ndarray, anticipated: bool = True) -> np.ndarray:
    """E: T x k shocks. Returns T x n deviations from steady state (levels, GDP_ss = 1)."""
    T = E.shape[0]
    n = sol["P"].shape[0]
    J = len(sol["thetas"]) - 1 if anticipated else 0
    X = np.zeros((T, n))
    prev = np.zeros(n)
    for t in range(T):
        x = sol["P"] @ prev
        for j in range(J + 1):
            if t + j < T:
                x = x + sol["thetas"][j] @ E[t + j]
        X[t] = x
        prev = x
    return X


def stacked(F: np.ndarray, G: np.ndarray, H: np.ndarray, M: np.ndarray, E: np.ndarray, extra: int = 150) -> np.ndarray:
    """Linear perfect-foresight solution by stacking all periods (terminal condition x = 0)."""
    T0, k = E.shape
    T = T0 + extra
    n = F.shape[0]
    Ef = np.vstack([E, np.zeros((extra, k))])
    A = lil_matrix((T * n, T * n))
    b = np.zeros(T * n)
    for t in range(T):
        rows = slice(t * n, (t + 1) * n)
        A[rows, t * n:(t + 1) * n] = G
        if t > 0:
            A[rows, (t - 1) * n:t * n] = H
        if t < T - 1:
            A[rows, (t + 1) * n:(t + 2) * n] = F
        b[rows] = -M @ Ef[t]
    X = spsolve(A.tocsr(), b).reshape(T, n)
    return X[:T0]


# ----------------------------------------------------------------------------- shock
def build_shock(cfg: dict, data: dict) -> dict:
    inp = cfg["inputs"]
    v01 = read_csv(ROOT / inp["shock_annual_v01"])
    v02 = read_csv(ROOT / inp["shock_annual_v02"])
    years = sorted({int(r["year"]) for r in v01})
    add01 = {(int(r["year"]), r["scenario"]): float(r["estimated_additional_rd_eur_mn"]) for r in v01}
    add02c = {int(r["year"]): float(r["estimated_additional_rd_eur_mn"]) for r in v02 if r["scenario"] == "central"}
    rules = cfg["shock_rules"]
    ext = rules["v02_extension_totals"]
    priv = rules["private_cofinancing_additional"]
    gdp = dict(data["series"]["GDP_CP_MEUR"])
    gdp_2026 = gdp[2025] * gdp[2025] / gdp[2024]
    gdp.setdefault(2026, gdp_2026)
    rows = []
    for sc in ("low", "central", "high"):
        tot = sum(add01[(y, sc)] for y in years) + ext[sc]
        for y in years:
            extra = add02c[y] - add01[(y, "central")]
            total = add01[(y, sc)] + extra * ext[sc] / ext["central"]
            priv_share = priv[sc] / tot
            rows.append({"scenario": sc, "year": y, "v01_eur_mn": add01[(y, sc)], "v02_extension_eur_mn": extra * ext[sc] / ext["central"],
                         "additional_rd_eur_mn": total, "priv_share": priv_share,
                         "G_RD_eur_mn": total * (1 - priv_share), "PRIV_RD_eur_mn": total * priv_share,
                         "gdp_nominal_meur": gdp[y], "gdp_status": "assumption" if y == 2026 and 2026 not in data["series"]["GDP_CP_MEUR"] else "Eurostat",
                         "G_RD_pct_gdp": 100 * total * (1 - priv_share) / gdp[y],
                         "PRIV_RD_pct_gdp": 100 * total * priv_share / gdp[y]})
    totals = {sc: sum(r["additional_rd_eur_mn"] for r in rows if r["scenario"] == sc) for sc in ("low", "central", "high")}
    return {"years": years, "rows": rows, "totals": totals, "gdp_2026": gdp_2026}


def shock_matrix(shock: dict, scenario: str, years: list[int], route: str = "default") -> np.ndarray:
    """T x k matrix (fractions of baseline GDP). route='IG' sends the whole shock to public investment (mapping B)."""
    E = np.zeros((len(years), len(INSTR)))
    for r in shock["rows"]:
        if r["scenario"] != scenario or r["year"] not in years:
            continue
        t = years.index(r["year"])
        g, x = r["G_RD_pct_gdp"] / 100, r["PRIV_RD_pct_gdp"] / 100
        if route == "default":
            E[t, 0], E[t, 1] = g, x
        elif route == "G_RD_only":
            E[t, 0] = g
        elif route == "PRIV_only":
            E[t, 1] = x
        elif route == "IG":
            E[t, 3] = g + x
    return E


# ----------------------------------------------------------------------------- measures (central, by linearity)
def measure_table(cfg: dict) -> list[dict]:
    inp = cfg["inputs"]
    rows = []
    for r in read_csv(ROOT / inp["measures_v01"]):
        rows.append({"measure_id": r["measure_id"], "measure_name": r["measure_name"], "instrument": "G_RD",
                     "additional_rd_central_eur_mn": float(r["additional_rd_central_eur_mn"]),
                     "rule": "Public research programme: additional R&D performed by universities/PROs -> G_RD",
                     "source": "m4c2_rd_measure_estimate_v0_1.csv"})
    rows += [
        {"measure_id": "M4C1_I4.1_PHD", "measure_name": "M4C1 I4.1 / research, PA and cultural-heritage PhDs",
         "instrument": "G_RD", "additional_rd_central_eur_mn": 118.8,
         "rule": "Public doctoral research -> G_RD", "source": "pnrr_research_portfolio_cofinancing_v0_2.md, section 1"},
        {"measure_id": "M4C1_I3.4_PHD", "measure_name": "M4C1 I3.4 / digital and green PhDs (sub-line)",
         "instrument": "G_RD", "additional_rd_central_eur_mn": 1.0,
         "rule": "Public doctoral research -> G_RD", "source": "pnrr_research_portfolio_cofinancing_v0_2.md, section 1"},
        {"measure_id": "M4C1_I4.1_UNI_TOPUP", "measure_name": "M4C1 I4.1 / university-host top-up",
         "instrument": "G_RD", "additional_rd_central_eur_mn": 8.8,
         "rule": "University/host contribution (public) -> G_RD", "source": "pnrr_research_portfolio_cofinancing_v0_2.md, section 1"},
    ]
    for r in read_csv(ROOT / inp["cofinancing_v02"]):
        if not r["execution_proxy_central"] or not r["private_or_other_cofinance_central_eur_mn"]:
            continue
        mid = r["measure_id"]
        exe = float(r["execution_proxy_central"])
        cof = float(r["private_or_other_cofinance_central_eur_mn"])
        if mid.startswith("M4C2_I3.3"):
            rd, ad = 0.50, 0.40  # I3.3 measure coefficients (v0.1) applied to enterprise contributions
        else:
            rd, ad = float(r["rd_relevance_central"]), float(r["additionality_central"])
        rows.append({"measure_id": mid + "_COFIN", "measure_name": r["measure_name"] + " / private co-financing",
                     "instrument": "PRIV_RD", "additional_rd_central_eur_mn": round(cof * exe * rd * ad, 3),
                     "rule": "Private/other co-financing x execution x R&D relevance x additionality -> PRIV_RD (no fiscal cost)",
                     "source": "pnrr_rd_cofinancing_v0_2.csv (central)"})
    return rows


# ----------------------------------------------------------------------------- benchmark and chi fit
def benchmark_path(cfg: dict, mdl: dict) -> dict:
    """Permanent R&D subsidy (QUEST-RD DP 192 Table 3 experiment), GDP % at 5/10/15/20 years and long run."""
    bm = cfg["benchmark"]
    Tb = 200
    Eb = np.zeros((Tb, len(INSTR)))
    for t in range(Tb):
        Eb[t, 2] = bm["subsidy_gdp"] * min(1.0, (t + 1) / bm["phase_in_years"])
    Xb = stacked(mdl["F"], mdl["G"], mdl["H"], mdl["M"], Eb, extra=400)
    gb = pct(Xb, mdl["ss"], "GDP")
    return {"5": gb[4], "10": gb[9], "15": gb[14], "20": gb[19], "long_run": gb[-1]}


def fit_chi(cfg: dict, targets: dict) -> tuple[float, dict]:
    """Calibrate chi by least squares on the five published QUEST-RD benchmark points."""
    pub = cfg["benchmark"]["published_gdp_pct"]

    def loss(chi: float) -> float:
        b = benchmark_path(cfg, build_model(cfg, targets, overrides={"chi": chi}, fixed_chi=True))
        return sum((b[k] - pub[k]) ** 2 for k in pub)

    opt = minimize_scalar(loss, bounds=(0.01, 0.15), method="bounded", options={"xatol": 1e-4})
    chi = round(float(opt.x), 4)
    return chi, benchmark_path(cfg, build_model(cfg, targets, overrides={"chi": chi}, fixed_chi=True))


# ----------------------------------------------------------------------------- run
CHI_FIT: dict = {}


def build_model(cfg: dict, targets: dict, case: str = "central", overrides: dict | None = None,
                fixed_chi: bool = False) -> dict:
    """fixed_chi=True only inside the chi fit; otherwise a 'fit_benchmark' chi is replaced by the fitted value."""
    ov = dict(overrides or {})
    if cfg["parameters"]["chi"][case] == "fit_benchmark" and "chi" not in ov:
        if "chi" not in CHI_FIT:
            CHI_FIT["chi"], CHI_FIT["benchmark"] = fit_chi(cfg, targets)
        ov["chi"] = CHI_FIT["chi"]
    p = params(cfg, case, ov)
    ss, der = steady_state(p, targets)
    F, G, H, M = jacobians(p, ss, der)
    sol = solve(F, G, H, M, cfg["horizon"]["news_leads"])
    return {"p": p, "ss": ss, "der": der, "F": F, "G": G, "H": H, "M": M, "sol": sol}


def pct(X: np.ndarray, ss: dict, var: str) -> np.ndarray:
    """Percent deviation from steady state (pp for r; % of baseline GDP for stocks around zero)."""
    i = IDX[var]
    if var in ("r",):
        return 100 * X[:, i]
    if var in ("Bf", "D", "NX", "EU", "GERD", "T"):
        return 100 * X[:, i]  # % of baseline GDP
    return 100 * X[:, i] / ss[var]


def run(write: bool = False) -> dict:
    cfg = load_config()
    data = load_data(cfg)
    targets = calibration_targets(cfg, data)
    years = list(range(cfg["horizon"]["first_year"], cfg["horizon"]["last_year"] + 1))
    shock = build_shock(cfg, data)
    base = build_model(cfg, targets)
    sol, ss = base["sol"], base["ss"]

    sims = {}
    for sc in ("low", "central", "high"):
        sims[sc] = simulate(sol, shock_matrix(shock, sc, years))
    sims["central_G_RD"] = simulate(sol, shock_matrix(shock, "central", years, "G_RD_only"))
    sims["central_PRIV"] = simulate(sol, shock_matrix(shock, "central", years, "PRIV_only"))
    sims["central_mapB_IG"] = simulate(sol, shock_matrix(shock, "central", years, "IG"))
    sims["central_surprise"] = simulate(sol, shock_matrix(shock, "central", years), anticipated=False)
    alt_map = "substitute" if cfg["public_rd_mapping"]["central"] == "complement" else "complement"
    alt = build_model(cfg, targets, overrides={"public_rd_mapping": alt_map})
    sims["central_mapA_" + alt_map] = simulate(alt["sol"], shock_matrix(shock, "central", years))

    # check 1: stacked perfect-foresight solution equals the recursive news solution
    Ec = shock_matrix(shock, "central", years)
    Xs = stacked(base["F"], base["G"], base["H"], base["M"], Ec)
    check_stacked = float(np.max(np.abs(Xs - sims["central"])))

    # check 2: QUEST-RD benchmark, permanent subsidy +0.065% GDP phased in over 5 years
    benchmark = benchmark_path(cfg, base)

    # multipliers: 1-year shock of 0.1% of GDP in year 1, per instrument (unanticipated = immediate)
    H_irf = 30
    mult = {}
    for k, ins in enumerate(INSTR):
        E1 = np.zeros((H_irf, len(INSTR)))
        E1[0, k] = 0.001
        X1 = simulate(sol, E1)
        g = pct(X1, ss, "GDP") / 0.1
        mult[ins] = {"impact": g[0], "y2": g[1], "y5": g[4], "y10": g[9], "y20": g[19], "y30": g[29],
                     "cum30": g.sum()}

    # sensitivities: one parameter at a time, central shock
    sens = []
    gdp_c = pct(sims["central"], ss, "GDP")
    for name, spec in cfg["parameters"].items():
        if spec["low"] == spec["high"] == spec["central"] or name == "chi" and False:
            continue
        for case in ("low", "high"):
            mdl = build_model(cfg, targets, overrides={name: spec[case]})
            route = "IG" if name == "eta_G" else "default"
            Xv = simulate(mdl["sol"], shock_matrix(shock, "central", years, route))
            gv = pct(Xv, mdl["ss"], "GDP")
            sens.append({"parameter": name, "case": case, "value": spec[case],
                         "gdp_2026": gv[years.index(2026)], "gdp_2030": gv[years.index(2030)],
                         "gdp_2050": gv[years.index(2050)], "peak": gv.max(),
                         "note": "mapping B (public capital)" if name == "eta_G" else ""})

    measures = measure_table(cfg)
    res = {"cfg": cfg, "data": data, "targets": targets, "years": years, "shock": shock, "base": base,
           "sims": sims, "check_stacked": check_stacked, "benchmark": benchmark, "multipliers": mult,
           "sensitivity": sens, "measures": measures, "gdp_central": gdp_c}
    if write:
        write_outputs(res)
    return res


def write_outputs(res: dict) -> None:
    OUTDIR.mkdir(parents=True, exist_ok=True)
    ss, years = res["base"]["ss"], res["years"]
    show = ["GDP", "Y", "TFP", "A", "LRDp", "LRDg", "H", "Hy", "WH", "C", "I", "K", "GERD", "D", "Bf", "r"]
    with open(OUTDIR / "results_by_year.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["scenario", "year"] + [f"{v}_dev" for v in show])
        for sc in ("low", "central", "high", "central_G_RD", "central_PRIV", "central_mapB_IG", "central_surprise",
                   [k for k in res["sims"] if k.startswith("central_mapA_")][0]):
            X = res["sims"][sc]
            cols = {v: pct(X, ss, v) for v in show}
            for t, y in enumerate(years):
                w.writerow([sc, y] + [round(cols[v][t], 6) for v in show])
    with open(OUTDIR / "shock_by_instrument.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(res["shock"]["rows"][0].keys()))
        w.writeheader()
        w.writerows(res["shock"]["rows"])
    with open(OUTDIR / "sensitivity.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(res["sensitivity"][0].keys()))
        w.writeheader()
        w.writerows(res["sensitivity"])
    g = {sc: pct(res["sims"][sc], ss, "GDP") for sc in res["sims"]}
    yi = {y: years.index(y) for y in (2021, 2024, 2026, 2030, 2040, 2050)}
    lines = [f"# QUEST-RD teaching core: results ({res['cfg']['version']})", "",
             "GDP, % deviation from baseline (no-PNRR R&D shock). Additional R&D shock v0.2, anticipated in 2021.", "",
             "| Scenario | " + " | ".join(str(y) for y in yi) + " | Peak |", "|---|" + "---:|" * (len(yi) + 1)]
    for sc in ("low", "central", "high", "central_mapB_IG", "central_surprise",
               [k for k in res["sims"] if k.startswith("central_mapA_")][0]):
        lines.append(f"| {sc} | " + " | ".join(f"{g[sc][i]:.4f}" for i in yi.values()) + f" | {g[sc].max():.4f} |")
    lines += ["", f"Shock totals (EUR m): " + ", ".join(f"{k} {v:.1f}" for k, v in res["shock"]["totals"].items()),
              f"Stacked vs recursive solution, max abs diff: {res['check_stacked']:.2e}",
              "Benchmark (permanent +0.065% GDP R&D subsidy, 5-year phase-in), GDP %: "
              + ", ".join(f"{k}: {v:.3f}" for k, v in res["benchmark"].items())
              + " (QUEST-RD EU published 0.0/0.1/0.2/0.2/0.4)", ""]
    (OUTDIR / "results_summary.md").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    r = run(write="--no-write" not in sys.argv)
    b = r["base"]
    print("psi_G", round(b["der"]["psi_G"], 4), "chi", b["p"]["chi"], "mu", round(b["der"]["mu"], 4), "kappa", round(b["der"]["kappa"], 4), "upsilon", round(b["der"]["upsilon"], 4), "sigma_H", round(b["der"]["sigma_H"], 4))
    print("solution: rho", round(b["sol"]["rho"], 4), "stable", b["sol"]["n_stable"], "unstable", b["sol"]["n_unstable"],
          "resid", f"{b['sol']['resid']:.1e}", "iters", b["sol"]["iterations"])
    print("stacked check", f"{r['check_stacked']:.2e}")
    print("GDP central", np.round(r["gdp_central"][[0, 3, 5, 9, 19, 29]], 4))
    print("benchmark", {k: round(v, 3) for k, v in r["benchmark"].items()})
    print("multipliers", {k: {kk: round(vv, 3) for kk, vv in v.items()} for k, v in r["multipliers"].items()})
    print("totals", r["shock"]["totals"])
    print("measure total central", round(sum(m["additional_rd_central_eur_mn"] for m in r["measures"]), 2))

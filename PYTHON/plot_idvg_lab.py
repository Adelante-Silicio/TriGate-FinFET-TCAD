#!/usr/bin/env python3
"""Self-contained Id-Vg plotter for Sentaurus .plt files.
Usage:  python3 plot_idvg_lab.py sweep_lin.plt [sweep_sat.plt] [outdir]
"""
import re, sys, json, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

GATE, DRAIN = "gate OuterVoltage", "drain TotalCurrent"
ICRIT = 1e-7
VD_LIN, VD_SAT = 0.05, 0.8


def read_idvg(path):
    text = open(path, errors="ignore").read()
    m = re.search(r"datasets\s*=\s*\[(.*?)\]", text, re.S)
    names = re.findall(r'"([^"]*)"', m.group(1))
    d = re.search(r"Data\s*\{(.*)\}", text, re.S)
    vals = np.array(d.group(1).split(), dtype=float)
    n = len(vals) // len(names)
    vals = vals[: n * len(names)].reshape(n, len(names))
    col = {k: vals[:, i] for i, k in enumerate(names)}
    vg, idx = np.unique(col[GATE], return_index=True)
    return vg, np.abs(col[DRAIN])[idx]


def L(i):
    return np.log10(np.maximum(i, 1e-30))


def metrics(vg, i, vd):
    li = L(i)
    k = np.where(li >= np.log10(ICRIT))[0]
    vth = float(np.interp(np.log10(ICRIT), li[k[0]-1:k[0]+1], vg[k[0]-1:k[0]+1])) if len(k) and k[0] > 0 else np.nan
    with np.errstate(divide="ignore", invalid="ignore"):
        ss = np.gradient(vg, li) * 1000
    mask = (i > 1e-14) & (i < ICRIT) & np.isfinite(ss) & (ss > 0)
    gm = np.gradient(i, vg)
    kk = int(np.argmax(gm))
    ioff = float(10 ** np.interp(0.0, vg, li)) if vg.min() <= 0 <= vg.max() else np.nan
    return {"Vd_V": vd, "Vth_const_current_V": vth,
            "Vth_max_gm_V": float(vg[kk] - i[kk]/gm[kk] - vd/2),
            "SS_min_mV_dec": float(ss[mask].min()) if mask.any() else np.nan,
            "Ion_A_at_Vg_max": float(i[-1]), "Vg_max_V": float(vg[-1]),
            "Ioff_A_at_Vg_0": ioff,
            "Ion_over_Ioff": float(i[-1]/ioff) if ioff == ioff else np.nan,
            "gm_max_S": float(gm.max()),
            "Id_at_Vg_min_A": float(i[0]), "Vg_min_V": float(vg[0])}


def main():
    a = sys.argv[1:]
    plts = [x for x in a if x.endswith(".plt")]
    dirs = [x for x in a if not x.endswith(".plt")]
    out = dirs[0] if dirs else "Results"
    if not plts:
        sys.exit("usage: python3 plot_idvg_lab.py sweep_lin.plt [sweep_sat.plt] [outdir]")
    os.makedirs(out, exist_ok=True)
    curves = {}
    for p, vd in zip(plts, (VD_LIN, VD_SAT)):
        curves[f"Vd = {vd} V"] = (*read_idvg(p), vd)
    res = {k: metrics(vg, i, vd) for k, (vg, i, vd) in curves.items()}
    if len(curves) == 2:
        k1, k2 = list(res)
        res["DIBL_mV_per_V"] = (res[k1]["Vth_const_current_V"] - res[k2]["Vth_const_current_V"]) * 1000 / (VD_SAT - VD_LIN)

    def fig(name, yl, fn, log=False, yl_lim=None):
        plt.figure(figsize=(7, 4.5))
        for k, (vg, i, vd) in curves.items():
            plt.plot(vg, fn(vg, i), label=k)
        if log: plt.yscale("log")
        if yl_lim: plt.ylim(*yl_lim)
        plt.title("Id-Vg Characteristics of 3D Tri-Gate n-FinFET")
        plt.xlabel("Gate Voltage, Vg (V)"); plt.ylabel(yl)
        plt.grid(True, which="both", alpha=0.3); plt.legend(); plt.tight_layout()
        plt.savefig(os.path.join(out, name), dpi=200); plt.close()

    def ssc(vg, i):
        with np.errstate(divide="ignore", invalid="ignore"):
            return np.gradient(vg, L(i)) * 1000

    fig("Id_Vg_log.png", "Drain Current, Id (A)", lambda v, i: i, log=True)
    fig("Id_Vg_linear.png", "Drain Current, Id (A)", lambda v, i: i)
    fig("gm_Vg.png", "Transconductance, gm (S)", lambda v, i: np.gradient(i, v))
    fig("SS_Vg.png", "Local SS (mV/dec)", ssc, yl_lim=(0, 400))
    json.dump(res, open(os.path.join(out, "metrics.json"), "w"), indent=2)
    print(json.dumps(res, indent=2))
    print("PNG files written to", os.path.abspath(out))


main()

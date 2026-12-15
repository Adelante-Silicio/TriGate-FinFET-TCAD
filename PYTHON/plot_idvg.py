#!/usr/bin/env python3
"""Id-Vg plots (PNG) + metrics from the Sentaurus .plt sweep files.

Example (run from repo root):
  python Python/plot_idvg.py \
      --lin SDevice/sweep_finfet_idvg_des.plt \
      --sat SDevice/sweep_finfet_idvg_sat_des.plt --out Results
"""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from tcad_utils import (read_idvg, metrics, gm, ss_curve, dibl_mv_per_v)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lin", required=True, help="Id-Vg .plt at low Vd")
    ap.add_argument("--sat", help="Id-Vg .plt at high Vd (enables DIBL)")
    ap.add_argument("--vd-lin", type=float, default=0.05)
    ap.add_argument("--vd-sat", type=float, default=0.8)
    ap.add_argument("--icrit", type=float, default=1e-7, help="constant-current Vth criterion [A]")
    ap.add_argument("--out", default="Results")
    a = ap.parse_args()

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)

    curves = {f"Vd = {a.vd_lin} V": (*read_idvg(a.lin), a.vd_lin)}
    if a.sat:
        curves[f"Vd = {a.vd_sat} V"] = (*read_idvg(a.sat), a.vd_sat)

    res = {k: metrics(vg, i, vd, a.icrit) for k, (vg, i, vd) in curves.items()}
    if a.sat:
        kl, ks = list(res)
        res["DIBL_mV_per_V"] = dibl_mv_per_v(res[kl]["Vth_cc_V"], res[ks]["Vth_cc_V"], a.vd_lin, a.vd_sat)

    def fig(name, ylabel, fn, logy=False, ylim=None):
        plt.figure(figsize=(7, 4.5))
        for k, (vg, i, vd) in curves.items():
            plt.plot(vg, fn(vg, i), label=k)
        if logy:
            plt.yscale("log")
        if ylim:
            plt.ylim(*ylim)
        plt.xlabel("Gate voltage $V_G$ (V)")
        plt.ylabel(ylabel)
        plt.grid(True, which="both", alpha=0.3)
        plt.legend()
        plt.tight_layout()
        plt.savefig(out / name, dpi=200)
        plt.close()

    fig("Id_Vg_log.png", "Drain current $I_D$ (A)", lambda v, i: i, logy=True)
    fig("Id_Vg_linear.png", "Drain current $I_D$ (A)", lambda v, i: i)
    fig("gm_Vg.png", "Transconductance $g_m$ (S)", gm)
    fig("SS_Vg.png", "Local SS (mV/dec)", ss_curve, ylim=(0, 400))

    (out / "metrics.json").write_text(json.dumps(res, indent=2))
    print(json.dumps(res, indent=2))
    print(f"PNG files written to {out.resolve()}")


if __name__ == "__main__":
    main()

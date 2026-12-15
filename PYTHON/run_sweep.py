#!/usr/bin/env python3
"""Parameter sweeps (geometry variations): generate -> run Sentaurus -> collect -> PNG plots.

Examples (run from repo root; dimensions in nm):
  python Python/run_sweep.py --param Wfin=5,7,10,15 --dry-run          # only create case folders
  python Python/run_sweep.py --param Wfin=5,7,10,15 --param Lg=20,30,40
  python Python/run_sweep.py --param Tox=1,2,3 --collect-only          # re-plot finished runs
  python Python/run_sweep.py --param Wfin=7,10 --param Lg=30,40 --grid # all combinations

Default mode varies ONE parameter at a time around the baseline.
Needs sde, snmesh, sdevice in PATH (unless --dry-run / --collect-only).
"""
import argparse
import csv
import itertools
import re
import subprocess
from pathlib import Path
from string import Template

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from tcad_utils import read_idvg, metrics, dibl_mv_per_v

ROOT = Path(__file__).resolve().parents[1]
BASE = {"Wfin": 10.0, "Hfin": 40.0, "Lg": 40.0, "Tox": 2.0}   # nm (matches the SDE file)
LS = 0.030   # source length [um], fixed in the SDE file
MESH_NAME = "finfet_balanced3"

MESH = Template("""Title "3D FinFET Mesh (sweep case)"

IOControls {
    EnableSections
    InputFile = "finfet_structure_restored_bnd.tdr"
}

Definitions {
    Constant "Dop.Channel" { Species = "BoronActiveConcentration"   Value = 1e16 }
    Constant "Dop.Source"  { Species = "ArsenicActiveConcentration" Value = 1e20 }
    Constant "Dop.Drain"   { Species = "ArsenicActiveConcentration" Value = 1e20 }
    Constant "Dop.Gate"    { Species = "ArsenicActiveConcentration" Value = 1e20 }

    Refinement "Global" {
        MaxElementSize = (0.010 0.010 0.010)
        MinElementSize = (0.002 0.002 0.002)
    }
    Refinement "Channel" {
        MaxElementSize = (0.005 0.0025 0.004)
        MinElementSize = (0.001 0.001 0.001)
    }
    Refinement "GateRegion" {
        MaxElementSize = (0.004 0.0020 0.003)
        MinElementSize = (0.001 0.001 0.001)
    }
    Refinement "SiOxInterface" {
        RefineFunction = MaxLenInt( Interface("Silicon","SiO2"), Value=0.001, factor=2 )
    }
}

Placements {
    Constant "Place.Channel" { Reference = "Dop.Channel" EvaluateWindow { Element = region ["R.Channel"] } }
    Constant "Place.Source"  { Reference = "Dop.Source"  EvaluateWindow { Element = region ["R.Source"]  } }
    Constant "Place.Drain"   { Reference = "Dop.Drain"   EvaluateWindow { Element = region ["R.Drain"]   } }
    Constant "Place.GateL" { Reference = "Dop.Gate" EvaluateWindow { Element = region ["R.GateLeft"]  } }
    Constant "Place.GateR" { Reference = "Dop.Gate" EvaluateWindow { Element = region ["R.GateRight"] } }
    Constant "Place.GateT" { Reference = "Dop.Gate" EvaluateWindow { Element = region ["R.GateTop"]   } }

    Refinement "GlobalPlacement" { Reference = "Global" }
    Refinement "ChannelPlacement" {
        Reference = "Channel"
        RefineWindow = cuboid [ ($cx0 -$cy 0.000), ($cx1 $cy $Hfin) ]
    }
    Refinement "GatePlacement" {
        Reference = "GateRegion"
        RefineWindow = cuboid [ ($gx0 -$gy -0.002), ($gx1 $gy $gz) ]
    }
    Refinement "InterfacePlacement" {
        Reference = "SiOxInterface"
        RefineWindow = material ["Silicon"]
    }
}
""")

STEPS = [
    ["sde", "-e", "-l", "finfet_structure_restored.scm"],
    ["snmesh", MESH_NAME],
    ["sdevice", "finfet_idvg_des.cmd"],
    ["sdevice", "finfet_idvg_sat_des.cmd"],
]


def case_name(c):
    return "_".join(f"{k}{c[k]:g}" for k in BASE)


def make_cases(params, grid):
    names = list(params)
    cases = [dict(BASE)]
    if grid:
        for combo in itertools.product(*(params[n] for n in names)):
            c = dict(BASE); c.update(dict(zip(names, combo))); cases.append(c)
    else:
        for n in names:
            for v in params[n]:
                c = dict(BASE); c[n] = v; cases.append(c)
    uniq, seen = [], set()
    for c in cases:
        if case_name(c) not in seen:
            seen.add(case_name(c)); uniq.append(c)
    return uniq


def build_case(c, d):
    d.mkdir(parents=True, exist_ok=True)
    scm = (ROOT / "SDE/finfet_structure_restored.scm").read_text()
    for k, v in c.items():
        scm, n = re.subn(rf"(\(define\s+{k}\s+)[-+0-9.eE]+(\))",
                         lambda m: f"{m.group(1)}{v/1000:.6f}{m.group(2)}", scm)
        if n != 1:
            raise RuntimeError(f"could not patch '(define {k} ...)' in the SDE file")
    (d / "finfet_structure_restored.scm").write_text(scm)

    W, H, L, T = (c[k] / 1000 for k in ("Wfin", "Hfin", "Lg", "Tox"))
    (d / f"{MESH_NAME}_msh.cmd").write_text(MESH.substitute(
        cx0=f"{LS-0.010:.4f}", cx1=f"{LS+L+0.010:.4f}", cy=f"{W/2:.4f}", Hfin=f"{H:.4f}",
        gx0=f"{LS:.4f}", gx1=f"{LS+L:.4f}", gy=f"{W/2+T+0.002:.4f}", gz=f"{H+T+0.002:.4f}"))

    for f in ("finfet_idvg_des.cmd", "finfet_idvg_sat_des.cmd"):
        txt = (ROOT / "SDevice" / f).read_text()
        txt = re.sub(r'Grid\s*=\s*"[^"]*"', f'Grid    = "{MESH_NAME}_msh.tdr"', txt)
        (d / f).write_text(txt)


def run_case(d):
    for cmd in STEPS:
        print(f"  [{d.name}] {' '.join(cmd)}")
        r = subprocess.run(cmd, cwd=d)
        if r.returncode != 0:
            print(f"  !! step failed (rc={r.returncode}); skipping rest of this case")
            return False
    return True


def collect(cases, root, icrit, vd_lin, vd_sat):
    rows = []
    for c in cases:
        d = root / case_name(c)
        fl, fs = d / "sweep_finfet_idvg_des.plt", d / "sweep_finfet_idvg_sat_des.plt"
        if not (fl.exists() and fs.exists()):
            print(f"  (no results yet for {d.name})"); continue
        vl, il = read_idvg(fl); vs, is_ = read_idvg(fs)
        ml, ms = metrics(vl, il, vd_lin, icrit), metrics(vs, is_, vd_sat, icrit)
        rows.append({**c, "name": d.name,
                     "Vth_lin_V": ml["Vth_cc_V"], "Vth_sat_V": ms["Vth_cc_V"],
                     "SS_mV_dec": ml["SS_mV_dec"], "Ion_A": ms["Ion_A"],
                     "Ioff_A": ms["Ioff_A"], "Ion_Ioff": ms["Ion_Ioff"],
                     "DIBL_mV_V": dibl_mv_per_v(ml["Vth_cc_V"], ms["Vth_cc_V"], vd_lin, vd_sat),
                     "_vl": vl, "_il": il, "_vs": vs, "_is": is_})
    return rows


def plots(rows, params, root):
    if not rows:
        print("nothing to plot"); return
    keys = ["name"] + list(BASE) + ["Vth_lin_V", "Vth_sat_V", "SS_mV_dec", "DIBL_mV_V", "Ion_A", "Ioff_A", "Ion_Ioff"]
    with open(root / "sweep_summary.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(keys)
        for r in rows: w.writerow([r[k] for k in keys])

    for p in params:
        sel = sorted([r for r in rows if all(r[k] == BASE[k] for k in BASE if k != p)], key=lambda r: r[p])
        if len(sel) < 2: continue
        fig, ax = plt.subplots(1, 2, figsize=(12, 4.5), sharey=True)
        for r in sel:
            ax[0].semilogy(r["_vl"], r["_il"], label=f"{p}={r[p]:g} nm")
            ax[1].semilogy(r["_vs"], r["_is"], label=f"{p}={r[p]:g} nm")
        ax[0].set_title("Linear region (low Vd)"); ax[1].set_title("Saturation (high Vd)")
        for a in ax:
            a.set_xlabel("Gate voltage (V)"); a.grid(True, which="both", alpha=0.3)
        ax[0].set_ylabel("Drain current (A)"); ax[1].legend()
        plt.tight_layout(); plt.savefig(root / f"IdVg_vs_{p}.png", dpi=200); plt.close()

        x = [r[p] for r in sel]
        fig, ax = plt.subplots(2, 2, figsize=(10, 7))
        for a, (k, lab, log) in zip(ax.ravel(), [("Vth_lin_V", "Vth (V)", False), ("SS_mV_dec", "SS (mV/dec)", False),
                                                  ("DIBL_mV_V", "DIBL (mV/V)", False), ("Ion_Ioff", "Ion/Ioff", True)]):
            a.plot(x, [r[k] for r in sel], "o-"); a.set_xlabel(f"{p} (nm)"); a.set_ylabel(lab)
            a.grid(True, alpha=0.3)
            if log: a.set_yscale("log")
        plt.tight_layout(); plt.savefig(root / f"metrics_vs_{p}.png", dpi=200); plt.close()
    print(f"CSV + PNG files in {root}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--param", action="append", default=[], help="NAME=v1,v2,...  (nm); NAME in Wfin,Hfin,Lg,Tox")
    ap.add_argument("--grid", action="store_true", help="all combinations instead of one-at-a-time")
    ap.add_argument("--dry-run", action="store_true", help="create case folders only")
    ap.add_argument("--collect-only", action="store_true", help="skip generation/run, just collect and plot")
    ap.add_argument("--icrit", type=float, default=1e-7)
    ap.add_argument("--vd-lin", type=float, default=0.05)
    ap.add_argument("--vd-sat", type=float, default=0.8)
    ap.add_argument("--out", default=str(ROOT / "Results" / "sweeps"))
    a = ap.parse_args()

    params = {}
    for s in a.param:
        k, v = s.split("=")
        if k not in BASE: raise SystemExit(f"unknown parameter {k}; choose from {list(BASE)}")
        params[k] = [float(x) for x in v.split(",")]
    if not params: raise SystemExit("give at least one --param, e.g. --param Wfin=5,7,10,15")

    root = Path(a.out); root.mkdir(parents=True, exist_ok=True)
    cases = make_cases(params, a.grid)
    print(f"{len(cases)} case(s) -> {root}")

    if not a.collect_only:
        for c in cases:
            d = root / case_name(c)
            build_case(c, d)
            if not a.dry_run:
                run_case(d)
    if not a.dry_run:
        plots(collect(cases, root, a.icrit, a.vd_lin, a.vd_sat), list(params), root)


if __name__ == "__main__":
    main()

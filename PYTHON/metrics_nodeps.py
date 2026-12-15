#!/usr/bin/env python3
"""No-dependency Id-Vg metrics + CSV. Usage: python3 metrics_nodeps.py sweep.plt [Vd] [out.csv]"""
import re, sys, math

GATE, DRAIN = "gate OuterVoltage", "drain TotalCurrent"
ICRIT = 1e-7

path = sys.argv[1]
vd = float(sys.argv[2]) if len(sys.argv) > 2 else 0.05
csv_out = sys.argv[3] if len(sys.argv) > 3 else "idvg.csv"

text = open(path, errors="ignore").read()
names = re.findall(r'"([^"]*)"', re.search(r"datasets\s*=\s*\[(.*?)\]", text, re.S).group(1))
vals = [float(x) for x in re.search(r"Data\s*\{(.*)\}", text, re.S).group(1).split()]
n, m = len(vals) // len(names), len(names)
ig, idr = names.index(GATE), names.index(DRAIN)
pts = sorted({(vals[r*m+ig], abs(vals[r*m+idr])) for r in range(n)})
vg = [p[0] for p in pts]; i = [max(p[1], 1e-30) for p in pts]
li = [math.log10(x) for x in i]

with open(csv_out, "w") as f:
    f.write("Vg_V,Id_A\n")
    for a, b in zip(vg, i): f.write(f"{a:.6f},{b:.6e}\n")

def interp(x, xs, ys):
    for k in range(1, len(xs)):
        if xs[k-1] <= x <= xs[k] and xs[k] != xs[k-1]:
            return ys[k-1] + (ys[k]-ys[k-1])*(x-xs[k-1])/(xs[k]-xs[k-1])
    return float("nan")

# Vth: constant current
vth = float("nan")
for k in range(1, len(vg)):
    if li[k] >= math.log10(ICRIT) > li[k-1]:
        vth = vg[k-1] + (vg[k]-vg[k-1])*(math.log10(ICRIT)-li[k-1])/(li[k]-li[k-1]); break
# SS: min dVg/dlog10(Id) in subthreshold window
ss = [ (vg[k+1]-vg[k]) / (li[k+1]-li[k]) * 1000 for k in range(len(vg)-1)
       if li[k+1] != li[k] and 1e-14 < i[k] < ICRIT and (vg[k+1]-vg[k])/(li[k+1]-li[k]) > 0 ]
# gm and Vth(max gm)
gm = [(i[k+1]-i[k])/(vg[k+1]-vg[k]) for k in range(len(vg)-1) if vg[k+1] != vg[k]]
kk = gm.index(max(gm)); vgm = 0.5*(vg[kk]+vg[kk+1]); idm = 0.5*(i[kk]+i[kk+1])
vth_gm = vgm - idm/gm[kk] - vd/2
ioff = 10**interp(0.0, vg, li) if vg[0] <= 0 <= vg[-1] else float("nan")

print(f"file                 : {path}")
print(f"points               : {len(vg)}  (Vg {vg[0]:.3f} .. {vg[-1]:.3f} V)")
print(f"Id at Vg_min         : {i[0]:.3e} A")
print(f"Vth (Id={ICRIT:g} A)   : {vth:.3f} V")
print(f"Vth (max gm, Vd={vd}) : {vth_gm:.3f} V")
print(f"SS (min)             : {min(ss):.1f} mV/dec" if ss else "SS: no points in window")
print(f"Ioff (Vg=0)          : {ioff:.3e} A")
print(f"Ion  (Vg={vg[-1]:.2f})    : {i[-1]:.3e} A")
print(f"Ion/Ioff             : {i[-1]/ioff:.3e}")
print(f"gm max               : {max(gm):.3e} S")
print(f"CSV written          : {csv_out}")

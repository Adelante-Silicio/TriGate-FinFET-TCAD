#!/usr/bin/env python3
"""Plot a 2D slice of a field from a Sentaurus 3D .tdr file (HDF5) as PNG.

BEST EFFORT: the internal HDF5 layout of .tdr files differs between Sentaurus
versions. Run with --inspect first. If the vertex/field lookup does not work for
your file, use Plots/finfet_contours.tcl (Sentaurus Visual) instead.

  python Python/plot_tdr.py snap.tdr --inspect
  python Python/plot_tdr.py snap.tdr --field eDensity --plane y --at 0 --log --out Results/eDensity_mid.png
  python Python/plot_tdr.py snap.tdr --field ElectrostaticPotential --plane x --at 0.050 --out Results/pot_x.png
Coordinates are in um (SDE units).
"""
import argparse
from pathlib import Path

import h5py
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm


def _name(attr):
    return attr.decode() if isinstance(attr, bytes) else str(attr)


def inspect(f):
    def show(n, o):
        extra = {k: _name(v) for k, v in list(o.attrs.items())[:4]}
        print(n, getattr(o, "shape", ""), extra)
    f.visititems(show)


def get_vertices(f):
    found = []
    f.visititems(lambda n, o: found.append(n) if isinstance(o, h5py.Dataset) and n.split("/")[-1] == "vertex" else None)
    if not found:
        raise RuntimeError("no 'vertex' dataset found - run with --inspect")
    v = f[found[0]][()]
    if v.dtype.names:
        v = np.column_stack([v[n] for n in v.dtype.names])
    return np.asarray(v, dtype=float).reshape(-1, 3)


def get_field(f, name):
    chunks = []
    def visit(n, o):
        if isinstance(o, h5py.Group) and "name" in o.attrs and _name(o.attrs["name"]) == name and "values" in o:
            chunks.append(o["values"][()])
    f.visititems(visit)
    if not chunks:
        raise RuntimeError(f"field '{name}' not found - run with --inspect")
    return np.concatenate([np.ravel(c) for c in chunks])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tdr")
    ap.add_argument("--inspect", action="store_true")
    ap.add_argument("--field", default="eDensity")
    ap.add_argument("--plane", choices="xyz", default="y", help="slice plane normal")
    ap.add_argument("--at", type=float, default=0.0, help="slice position [um]")
    ap.add_argument("--tol", type=float, default=0.0015, help="slab half-thickness [um]")
    ap.add_argument("--log", action="store_true")
    ap.add_argument("--out", default="slice.png")
    a = ap.parse_args()

    with h5py.File(a.tdr, "r") as f:
        if a.inspect:
            inspect(f); return
        xyz, val = get_vertices(f), get_field(f, a.field)

    if len(val) != len(xyz):
        raise SystemExit(f"field has {len(val)} values but there are {len(xyz)} vertices "
                         "(region-wise storage) - use Plots/finfet_contours.tcl instead")
    ax = "xyz".index(a.plane)
    keep = np.abs(xyz[:, ax] - a.at) <= a.tol
    if keep.sum() < 3:
        raise SystemExit("no vertices near that plane - change --at / --tol")
    u, v = [i for i in range(3) if i != ax]
    pts, c = xyz[keep] * 1000.0, val[keep]          # nm
    plt.figure(figsize=(7, 5))
    norm = LogNorm(vmin=max(c[c > 0].min(), 1e-3 * c.max()), vmax=c.max()) if a.log and (c > 0).any() else None
    sc = plt.scatter(pts[:, u], pts[:, v], c=c, s=6, norm=norm, cmap="viridis")
    plt.colorbar(sc, label=a.field)
    plt.xlabel(f"{'xyz'[u]} (nm)"); plt.ylabel(f"{'xyz'[v]} (nm)")
    plt.title(f"{a.field}  @ {a.plane} = {a.at*1000:g} nm")
    plt.gca().set_aspect("equal"); plt.tight_layout()
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(a.out, dpi=200); plt.close()
    print("saved", a.out)


if __name__ == "__main__":
    main()

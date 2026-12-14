"""Helpers: read Sentaurus .plt (DF-ISE text) files and extract Id-Vg metrics."""
import re
import numpy as np


def read_plt(path):
    """Return {dataset_name: numpy array} from a Sentaurus .plt file."""
    text = open(path, errors="ignore").read()
    m = re.search(r"datasets\s*=\s*\[(.*?)\]", text, re.S)
    if not m:
        raise ValueError(f"{path}: no 'datasets' list found (is it a .plt file?)")
    names = re.findall(r'"([^"]*)"', m.group(1))
    d = re.search(r"Data\s*\{(.*)\}", text, re.S)
    vals = np.array(d.group(1).split(), dtype=float)
    n = len(vals) // len(names)
    vals = vals[: n * len(names)].reshape(n, len(names))
    return {k: vals[:, i] for i, k in enumerate(names)}


def read_idvg(path, gate="gate OuterVoltage", drain="drain TotalCurrent"):
    """Return (Vg, |Id|) sorted by Vg, duplicate Vg points removed."""
    d = read_plt(path)
    vg, idx = np.unique(d[gate], return_index=True)
    return vg, np.abs(d[drain])[idx]


def _log(i):
    return np.log10(np.maximum(i, 1e-30))


def vth_const_current(vg, i, icrit=1e-7):
    li = _log(i)
    idx = np.where(li >= np.log10(icrit))[0]
    if len(idx) == 0:
        return np.nan
    k = idx[0]
    if k == 0:
        return float(vg[0])
    return float(np.interp(np.log10(icrit), li[k - 1:k + 1], vg[k - 1:k + 1]))


def gm(vg, i):
    return np.gradient(i, vg)


def vth_max_gm(vg, i, vd):
    g = gm(vg, i)
    k = int(np.argmax(g))
    return float(vg[k] - i[k] / g[k] - vd / 2.0)


def ss_curve(vg, i):
    """Local subthreshold swing in mV/dec."""
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.gradient(vg, _log(i)) * 1000.0


def ss_min(vg, i, icrit=1e-7, floor=1e-14):
    s = ss_curve(vg, i)
    mask = (i > floor) & (i < icrit) & np.isfinite(s) & (s > 0)
    return float(s[mask].min()) if mask.any() else np.nan


def metrics(vg, i, vd, icrit=1e-7):
    ioff = float(10 ** np.interp(0.0, vg, _log(i))) if vg.min() <= 0.0 <= vg.max() else np.nan
    return {
        "Vth_cc_V": vth_const_current(vg, i, icrit),
        "Vth_gm_V": vth_max_gm(vg, i, vd),
        "SS_mV_dec": ss_min(vg, i, icrit),
        "Ion_A": float(i[-1]),
        "Ioff_A": ioff,
        "Ion_Ioff": float(i[-1] / ioff) if ioff and np.isfinite(ioff) else np.nan,
        "gm_max_S": float(gm(vg, i).max()),
    }


def dibl_mv_per_v(vth_lin, vth_sat, vd_lin, vd_sat):
    return float((vth_lin - vth_sat) * 1000.0 / (vd_sat - vd_lin))

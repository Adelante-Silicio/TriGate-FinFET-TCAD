# 3D Tri-Gate n-FinFET TCAD Simulation

A three-dimensional tri-gate n-channel FinFET modelled and simulated with **Synopsys Sentaurus TCAD**.
The repository contains the full flow: structure creation, 3D meshing, electrical simulation
(Id–Vg at low and high drain bias), automated post-processing in Python, and geometry sweeps.

## Device specifications

| Parameter | Value |
|---|---|
| Architecture | 3D tri-gate (gate wraps left, right and top of the fin) |
| Gate length (Lg) | 40 nm |
| Fin width (Wfin) | 10 nm |
| Fin height (Hfin) | 40 nm |
| Gate oxide (SiO₂) thickness | 2 nm |
| Gate (n⁺ poly-Si) thickness | 20 nm |
| Source / drain length | 30 nm each |
| Channel doping | Boron, 1 × 10¹⁶ cm⁻³ |
| Source / drain doping | Arsenic, 1 × 10²⁰ cm⁻³ |
| Gate doping | Arsenic, 1 × 10²⁰ cm⁻³ (n⁺ poly) |

## Tools

- Synopsys Sentaurus Structure Editor (SDE)
- Synopsys Sentaurus Mesh (SMesh / `snmesh`)
- Synopsys Sentaurus Device (SDevice)
- Synopsys Sentaurus Visual (SVisual)
- Python 3 (`numpy`, `matplotlib`, `h5py`) for post-processing

## Project structure

```
TriGate-FinFET-TCAD/
├── README.md
├── PROJECT_INFO.md
├── requirements.txt
├── .gitignore
│
├── SDE/
│   └── finfet_structure_restored.scm     # 3D geometry, contacts (parametrised with (define ...))
├── SMesh/
│   └── finfet_balanced3_msh.cmd          # doping placement + refinement windows
├── Mesh_Files/
│   ├── finfet_structure_restored_bnd.tdr # device structure written by SDE
│   └── finfet_balanced3_msh.tdr          # 3D mesh written by snmesh (~46,000 elements)
├── SDevice/
│   ├── finfet_fullgate_des.cmd           # equilibrium (zero-bias) check
│   ├── finfet_lowdrain_des.cmd           # drain ramp to 0.05 V
│   ├── finfet_idvg_des.cmd               # Id-Vg, Vd = 0.05 V (linear region)
│   └── finfet_idvg_sat_des.cmd           # Id-Vg, Vd = 0.8 V (saturation, for DIBL)
├── Plots/
│   ├── finfet_plots.tcl                  # SVisual: Id-Vg PNGs
│   └── finfet_contours.tcl               # SVisual: 3D cut-plane contour PNGs
├── Python/
│   ├── tcad_utils.py                     # .plt reader + Vth / SS / gm / DIBL extraction
│   ├── plot_idvg.py                      # Id-Vg, gm, SS PNGs + metrics.json
│   ├── plot_tdr.py                       # 2D slice of a field from a .tdr (HDF5)
│   ├── plot_idvg_lab.py                  # single-file Id-Vg plotter (numpy + matplotlib)
│   ├── metrics_nodeps.py                 # Vth / SS / Ion metrics + CSV, plain Python only
│   └── run_sweep.py                      # geometry sweeps: generate -> run -> collect -> PNG
└── Results/
    ├── FinFET_results.txt
    └── *.png                             # generated plots
```

## Simulation workflow

1. **Structure (SDE)** – source, channel and drain silicon; 2 nm SiO₂ on both fin sidewalls and the top;
   n⁺ poly-Si gate wrapping the fin on three sides. The left, right and top gate pieces are all assigned to the
   **same `gate` contact**, so every gate face is driven. Source and drain contacts are on the end faces of the fin.
2. **Mesh (SMesh)** – doping (channel, source, drain, gate) is placed here; refinement windows cover the whole device,
   the channel, the gate region and the Si/SiO₂ interface (≥ 4 elements across the 10 nm fin). The resulting mesh has
   about 46,000 elements. Without these placements `snmesh` produces only ~90 elements and the simulation is meaningless.
3. **Equilibrium** – Poisson, then coupled Poisson–electron–hole solution at zero bias.
4. **Id–Vg, linear region** – gate ramped to −0.5 V, drain to 0.05 V (ramps written to `ramp_*.plt`),
   then the gate swept from −0.5 V to 0.8 V (`sweep_finfet_idvg_des.plt`). 3D snapshots are saved at
   Vg = −0.5, 0, 0.4 and 0.8 V.
5. **Id–Vg, saturation** – same sweep at Vd = 0.8 V (`sweep_finfet_idvg_sat_des.plt`).
6. **Post-processing** – Python extracts Vth, SS, DIBL, Ion/Ioff and gm and writes PNG plots.

Physics: Fermi statistics, doping-dependent mobility, high-field saturation, normal-field mobility degradation,
OldSlotboom band-gap narrowing.

## How to run

```bash
pip install -r requirements.txt

# 1. structure (writes finfet_structure_restored_bnd.tdr in the current folder)
sde -e -l SDE/finfet_structure_restored.scm

# 2. mesh: the boundary file must be in SMesh/, and the argument ends in _msh
cp finfet_structure_restored_bnd.tdr SMesh/
cd SMesh
snmesh finfet_balanced3_msh
cp finfet_balanced3_msh.tdr ..          # SDevice reads ../finfet_balanced3_msh.tdr
cd ..

# 3. device simulation
cd SDevice
sdevice finfet_idvg_des.cmd
sdevice finfet_idvg_sat_des.cmd
cd ..

# 4. plots (PNG)
python Python/plot_idvg.py --lin SDevice/sweep_finfet_idvg_des.plt \
                           --sat SDevice/sweep_finfet_idvg_sat_des.plt --out Results
cd SDevice && svisual -batch ../Plots/finfet_contours.tcl     # contour PNGs -> ../Results
```

**Checks after each step**

| Step | Check |
|---|---|
| `sde` | `finfet_structure_restored_bnd.tdr` has today's timestamp |
| `snmesh` | log reports tens of thousands of elements (about 46,000), file size ~560 KB |
| `sdevice` | `NumberOfVertices` in `finfet_idvg_des.log` is in the thousands, not tens |

**Common problems**

- `Couldn't locate boundary file ..._bnd.tdr`: the boundary `.tdr` is not in the folder where `snmesh` runs.
- Mesh has only ~90 elements: `snmesh` ran without reading the command file. Call it as `snmesh finfet_balanced3_msh`
  (with `_msh`) so it finds `finfet_balanced3_msh.cmd`.

## Mesh and structure files

`Mesh_Files/` contains the boundary file (`*_bnd.tdr`) and the mesh (`*_msh.tdr`) so the geometry and mesh can be opened
without rerunning SDE or snmesh:

```bash
svisual Mesh_Files/finfet_balanced3_msh.tdr &
```

Generated simulation outputs (`*.plt`, `*.log`, snapshot `*.tdr`) are not committed; `.gitignore` excludes them.

## Output plots (PNG)

| File | Content |
|---|---|
| `Results/Id_Vg_log.png` | Id–Vg, log scale, Vd = 0.05 V and 0.8 V |
| `Results/Id_Vg_linear.png` | Id–Vg, linear scale |
| `Results/gm_Vg.png` | Transconductance gm vs Vg |
| `Results/SS_Vg.png` | Local subthreshold swing vs Vg |
| `Results/metrics.json` | Vth (constant-current and max-gm), SS, Ion, Ioff, Ion/Ioff, DIBL |
| `Results/*_eDensity_*.png` | Electron density, mid-plane and cross-section |
| `Results/*_ElectrostaticPotential_*.png` | Potential contours |
| `Results/*_ElectricField_*.png` | Electric-field contours |

![Id-Vg log](Results/Id_Vg_log.png)
![Id-Vg linear](Results/Id_Vg_linear.png)

## Geometry sweeps (design variations)

`Python/run_sweep.py` patches the geometry in the SDE file, regenerates the mesh windows, runs the full flow for every
case and plots the comparison (dimensions in nm):

```bash
python Python/run_sweep.py --param Wfin=5,7,10,15      # fin width
python Python/run_sweep.py --param Lg=20,30,40,60      # gate length (short-channel effects)
python Python/run_sweep.py --param Hfin=30,40,50       # fin height
python Python/run_sweep.py --param Tox=1,2,3           # oxide thickness
python Python/run_sweep.py --param Wfin=7,10 --param Lg=30,40 --grid   # all combinations
python Python/run_sweep.py --param Wfin=5,10 --dry-run                 # only create case folders
python Python/run_sweep.py --param Wfin=5,10 --collect-only            # re-plot finished runs
```

Output in `Results/sweeps/`: `sweep_summary.csv`, `IdVg_vs_<param>.png`, `metrics_vs_<param>.png`
(Vth, SS, DIBL and Ion/Ioff versus the swept parameter).

## Results

Id–Vg, linear region (Vd = 0.05 V), gate swept from −0.5 V to 0.8 V on the refined mesh (46,010 elements).
Extracted with `Python/plot_idvg.py` (constant-current Vth uses Id = 1e-7 A).

| Quantity | Vd = 0.05 V | 
|---|---|---|
| Vth (constant current, 1e-7 A) | −0.172 V | 
| Vth (maximum-gm extrapolation) | −0.122 V | 
| Minimum subthreshold swing | 64.8 mV/dec | 
| Id at Vg = −0.5 V | 1.0 × 10⁻¹² A | 
| Id at Vg = 0 V | 4.0 µA | 
| Ion (Vg = 0.8 V) | 20.0 µA | 
| Peak transconductance gm | 41.1 µS |
| DIBL | pending (needs the Vd = 0.8 V sweep) | 

**Observations**

- The subthreshold swing of about 65 mV/dec is close to the 60 mV/dec limit at 300 K, which shows the strong
  electrostatic control of the wrapped gate on a 10 nm fin.
- The threshold voltage is negative, so the device is normally-on at Vg = 0 V (Id = 4.0 µA). The cause is the n⁺
  polysilicon gate on a lightly doped p-type channel, whose work-function difference shifts Vth negatively. For this
  reason the usual Ion/Ioff with Ioff taken at Vg = 0 V is not meaningful here. Over the full −0.5 to 0.8 V window the
  current changes by about seven orders of magnitude (1e-12 A to 2e-5 A).
- The current flattens at high gate voltage, which is consistent with series resistance in the narrow source and drain
  fin sections at the low drain bias of 0.05 V.
- A positive Vth requires a different gate work function (for example a mid-gap metal gate, about 4.6 eV) and is
  listed as a design variation.

An earlier run of the original structure (gate swept 0–0.8 V, Vd = 0.05 V) gave Id = 3.721 µA at Vg = 0.8 V.
That structure had the two sidewall gate regions without a gate contact and a very coarse mesh, so those numbers are
superseded by the results above.

## Future scope

- Quantum-confinement correction (density-gradient) for the 10 nm fin
- Self-heating and temperature sweeps (250–400 K)
- Gate work-function (mid-gap metal gate) to obtain a positive Vth, and high-k (HfO₂) variations
- AC analysis: C–V, cut-off frequency fT
- Variability: random fin width / line-edge roughness

## Disclaimer

This project is for educational and academic purposes only. Results depend on the defined structure, doping profiles,
physical models and bias conditions used in Sentaurus TCAD. They are simulation outputs, not measured silicon-device
data, and may differ from fabricated devices.

## Conclusion

This project covers the design and electrical characterisation of a 3D tri-gate FinFET in Sentaurus TCAD: structure
creation, 3D mesh generation, Id–Vg simulation, automated parameter extraction (Vth, SS, DIBL, Ion/Ioff) and
geometry-variation studies.

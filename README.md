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
- Synopsys Sentaurus Mesh (SMesh)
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
│   └── finfet_structure_restored.scm     
├── SMesh/
│   └── finfet_balanced_msh.cmd          
├── SDevice/
│   ├── finfet_fullgate_des.cmd           
│   ├── finfet_lowdrain_des.cmd           
│   ├── finfet_idvg_des.cmd               
│   └── finfet_idvg_sat_des.cmd           
├── Plots/
│   ├── finfet_plots.tcl                  
│   └── finfet_contours.tcl               
├── Python/
│   ├── tcad_utils.py                     
│   ├── plot_idvg.py                      
│   ├── plot_tdr.py                       
│   └── run_sweep.py                      
└── Results/
    ├── FinFET_results.txt
    └── *.png                             
```

## Simulation workflow

1. **Structure (SDE)** – source, channel and drain silicon; 2 nm SiO₂ on both fin sidewalls and the top;
   n⁺ poly-Si gate wrapping the fin on three sides. The left, right and top gate pieces are all assigned to the
   **same `gate` contact**, so every gate face is driven. Source and drain contacts are on the end faces of the fin.
2. **Mesh (SMesh)** – doping (channel, source, drain, gate) is placed here; refinement windows cover the channel,
   the gate region and the Si/SiO₂ interface (≥ 4 elements across the 10 nm fin).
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

# 1. structure -> mesh
sde -e -l SDE/finfet_structure_restored.scm
snmesh SMesh/finfet_balanced3          # run from the folder containing the *_bnd.tdr file

# 2. device simulation
cd SDevice
sdevice finfet_idvg_des.cmd
sdevice finfet_idvg_sat_des.cmd
cd ..

# 3. plots (PNG)
python Python/plot_idvg.py --lin SDevice/sweep_finfet_idvg_des.plt \
                           --sat SDevice/sweep_finfet_idvg_sat_des.plt --out Results
cd SDevice && svisual -batch ../Plots/finfet_contours.tcl     # contour PNGs -> ../Results
```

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

| Quantity | Vd = 0.05 V | Vd = 0.8 V |
|---|---|---|
| Vth (constant current) | – | – |
| Subthreshold swing | – mV/dec | – mV/dec |
| Ion (Vg = 0.8 V) | – | – |
| Ioff (Vg = 0 V) | – | – |
| DIBL | – mV/V | |

## Future scope

- Quantum-confinement correction (density-gradient) for the 10 nm fin
- Self-heating and temperature sweeps (250–400 K)
- Gate work-function and high-k (HfO₂) variations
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

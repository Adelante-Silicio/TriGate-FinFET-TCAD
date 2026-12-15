# PROJECT INFORMATION

## Project Title
Design and Electrical Characterization of a 3D Tri-Gate FinFET Using Synopsys Sentaurus TCAD

---

## 1. Project Overview
This project covers the design, simulation, and electrical characterization of a three-dimensional (3D) N-channel Tri-Gate Fin Field-Effect Transistor (FinFET) using Synopsys Sentaurus TCAD.

FinFET technology was developed to overcome the short-channel effects and leakage problems of conventional planar MOSFETs. In a Tri-Gate FinFET the gate wraps around three sides of the silicon fin (left, right and top), which gives much better electrostatic control of the channel.

The project covers the full flow: creating the device structure, generating a 3D mesh, running electrical simulations at two drain biases, and post-processing the results with Sentaurus Visual and Python. It also includes an automated geometry-sweep tool for design-variation studies.

---

## 2. Project Objectives
- Design a 3D Tri-Gate FinFET structure with a gate wrapped on three sides of the fin.
- Define the semiconductor, oxide and gate regions and assign the source, drain and gate contacts.
- Generate a refined 3D mesh (fin, gate region and Si/SiO₂ interface).
- Simulate Id–Vg characteristics in the linear region (Vd = 0.05 V) and in saturation (Vd = 0.8 V).
- Extract threshold voltage, subthreshold swing, DIBL, Ion/Ioff and transconductance.
- Study the effect of fin width, fin height, gate length and oxide thickness.
- Visualize carrier density, potential and electric field inside the device.

---

## 3. Software and Tools
| Item | Tool |
|---|---|
| TCAD platform | Synopsys Sentaurus TCAD |
| Structure editor | Sentaurus Structure Editor (SDE) |
| Mesh generator | Sentaurus Mesh (`snmesh`) |
| Device simulator | Sentaurus Device (SDevice) |
| Visualisation | Sentaurus Visual (SVisual) |
| Post-processing | Python 3 (`numpy`, `matplotlib`, `h5py`) |
| Operating system | Red Hat Enterprise Linux 8 |

---

## 4. Device Specifications
| Parameter | Value |
|---|---|
| Device type | N-channel Tri-Gate FinFET |
| Gate length (Lg) | 40 nm |
| Fin width (Wfin) | 10 nm |
| Fin height (Hfin) | 40 nm |
| Gate oxide (SiO₂) thickness | 2 nm |
| Gate material | n⁺ polysilicon, 20 nm thick |
| Source / drain length | 30 nm each |
| Channel doping | Boron, 1 × 10¹⁶ cm⁻³ |
| Source / drain doping | Arsenic, 1 × 10²⁰ cm⁻³ |
| Gate doping | Arsenic, 1 × 10²⁰ cm⁻³ |

Physical models: Fermi statistics, doping-dependent mobility, high-field velocity saturation, normal-field mobility degradation, OldSlotboom band-gap narrowing.

---

## 5. Simulation Methodology

**Step 1 – Structure creation (SDE).**
`SDE/finfet_structure_restored.scm` builds the source, channel and drain silicon regions, the 2 nm gate oxide, and the polysilicon gate on the left, right and top of the fin. All three gate pieces are assigned to the same `gate` contact so that every gate face is biased.

**Step 2 – Mesh generation (SMesh).**
`SMesh/finfet_balanced3_msh.cmd` places the channel, source, drain and gate doping and defines the refinement windows (whole device, channel, gate region and Si/SiO₂ interface, with at least 4 elements across the fin width). The boundary file `finfet_structure_restored_bnd.tdr` is copied into `SMesh/` and the mesher is run as `snmesh finfet_balanced3_msh`. The resulting mesh has about 46,000 elements. The `_msh` suffix in the command is needed so that `snmesh` finds and reads the command file.

**Step 3 – Device simulation (SDevice).**
- Equilibrium check (`finfet_fullgate_des.cmd`) and drain ramp check (`finfet_lowdrain_des.cmd`).
- `finfet_idvg_des.cmd`: gate ramped to −0.5 V, drain to 0.05 V, then Vg swept from −0.5 V to 0.8 V.
- `finfet_idvg_sat_des.cmd`: the same sweep at Vd = 0.8 V.
- The ramps are written to separate `ramp_*.plt` files, so the `sweep_*.plt` files contain only the gate sweep. 3D snapshots are saved at Vg = −0.5, 0, 0.4 and 0.8 V.

**Step 4 – Electrical characterization.**
`Python/plot_idvg.py` reads the sweep files and produces the Id–Vg (log and linear), gm and subthreshold-swing plots as PNG, plus `metrics.json` containing Vth, SS, Ion, Ioff, Ion/Ioff and DIBL.

**Step 5 – Field visualisation.**
`Plots/finfet_contours.tcl` (SVisual) and `Python/plot_tdr.py` export electron density, electrostatic potential and electric-field cut planes from the 3D snapshots as PNG.

**Step 6 – Design variations.**
`Python/run_sweep.py` changes Wfin, Hfin, Lg or Tox, runs the whole flow for each case and plots Vth, SS, DIBL and Ion/Ioff against the swept parameter.

---

### Run commands
```bash
sde -e -l SDE/finfet_structure_restored.scm
cp finfet_structure_restored_bnd.tdr SMesh/ && cd SMesh
snmesh finfet_balanced3_msh
cp finfet_balanced3_msh.tdr .. && cd ../SDevice
sdevice finfet_idvg_des.cmd
sdevice finfet_idvg_sat_des.cmd
```

### Verification checks
- The `_bnd.tdr` file has a current timestamp after `sde`.
- The mesh log reports about 46,000 elements (a mesh of only ~90 elements means the refinement was not applied).
- `NumberOfVertices` in the SDevice log is in the thousands.

---

## 6. Extracted Parameters

| Parameter | Method |
|---|---|
| Threshold voltage (Vth) | Constant-current criterion (default 1e-7 A) and maximum-gm extrapolation |
| Subthreshold swing (SS) | Minimum of dVg / d(log10 Id) over the subthreshold region, in mV/dec |
| DIBL | (Vth,lin − Vth,sat) / (Vd,sat − Vd,lin), in mV/V |
| Ion / Ioff | Id at Vg = 0.8 V and at Vg = 0 V |
| Transconductance | gm = dId / dVg |

---

## 7. Simulation Results

Id–Vg at Vd = 0.05 V, Vg swept from −0.5 V to 0.8 V on the refined mesh (46,010 elements, 8,865 vertices).

| Quantity | Vd = 0.05 V | Vd = 0.8 V |
|---|---|---|
| Vth (constant current, 1e-7 A) | −0.172 V | pending |
| Vth (maximum-gm extrapolation) | −0.122 V | pending |
| Minimum subthreshold swing | 64.8 mV/dec | pending |
| Id at Vg = −0.5 V | 1.0 × 10⁻¹² A | pending |
| Id at Vg = 0 V | 4.0 µA | pending |
| Ion (Vg = 0.8 V) | 20.0 µA | pending |
| Peak transconductance gm | 41.1 µS | pending |
| DIBL | pending (needs the Vd = 0.8 V sweep) | |

**Interpretation**
- The subthreshold swing of about 65 mV/dec is close to the ideal 60 mV/dec at 300 K, indicating strong gate control.
- Vth is negative: the n⁺ poly gate on a lightly doped p-channel makes the device normally-on at Vg = 0 V. The conventional Ion/Ioff with Ioff at Vg = 0 V is therefore not reported. Across the full sweep the current spans about seven decades (1e-12 A to 2e-5 A).
- The drain current flattens at high Vg, consistent with source/drain series resistance in the narrow fin at low Vd.
- Next step: a mid-gap gate work function (about 4.6 eV) to shift Vth positive.

---

## 8. Project Directory Structure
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
│   └── finfet_balanced3_msh.cmd
├── Mesh_Files/
│   ├── finfet_structure_restored_bnd.tdr
│   └── finfet_balanced3_msh.tdr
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

---

## 9. Variations Available
- **Geometry:** fin width, fin height, gate length, oxide thickness (`run_sweep.py`).
- **Doping:** channel and source/drain concentration.
- **Materials:** high-k dielectric (HfO₂), gate work function.
- **Physics:** quantum correction, self-heating, temperature sweep (250–400 K).
- **Bias:** additional Vd values, Id–Vd families, AC analysis (C–V, fT).

---

## 10. Expected Outcomes
- A working 3D Tri-Gate FinFET structure with all gate faces biased.
- A refined 3D mesh (about 46,000 elements) that resolves the fin and the oxide interface, stored in `Mesh_Files/`.
- Id–Vg curves in the subthreshold, linear and saturation regimes.
- Extracted Vth, SS, DIBL and Ion/Ioff, with PNG plots of the characteristics.
- Contour plots of carrier density, potential and field.
- A comparison of how the geometry affects short-channel behaviour.

---

## 11. Conclusion
This project demonstrates the design and electrical characterization of a 3D Tri-Gate FinFET using Synopsys Sentaurus TCAD. It provides practical experience in semiconductor device modelling, 3D meshing, numerical device simulation, automated parameter extraction and geometry-variation studies.

---

## Disclaimer
This project is intended for educational and academic purposes only. Simulation results are based on the defined device structure, doping profiles, physical models, and bias conditions used in Sentaurus TCAD. The reported values are simulation-specific and may differ from experimental or fabricated device characteristics.

---

**Project Category:** Semiconductor Device Modelling and TCAD Simulation
**Technology:** FinFET
**Simulation Type:** 3D Device-Level Simulation

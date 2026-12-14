## 3D Tri-Gate n-FinFET TCAD Simulation

## Project Overview

A three-dimensional (3D) tri-gate n-channel FinFET was designed and electrically simulated using Synopsys Sentaurus TCAD. The project focuses on device structure creation, 3D mesh generation, electrical simulation, and Id–Vg characterization.

## Device Specifications

| Parameter | Value |
|---|---:|
| Device architecture | 3D Tri-Gate n-FinFET |
| Gate length | 40 nm |
| Fin width | 10 nm |
| Fin height | 40 nm |
| Gate oxide thickness | 2 nm |
| Gate material thickness | 20 nm |
| Channel doping | Boron, 1 × 10¹⁶ cm⁻³ |
| Source/Drain doping | Arsenic, 1 × 10²⁰ cm⁻³ |

## Tools Used

- Synopsys Sentaurus Structure Editor (SDE)
- Synopsys Sentaurus Mesh (SMesh)
- Synopsys Sentaurus Device (SDevice)
- Synopsys Sentaurus Visual (SVisual)

## Simulation Workflow

1. Designed the 3D FinFET structure with source, channel, drain, gate, and oxide regions.
2. Defined semiconductor doping concentrations.
3. Generated the 3D tetrahedral mesh.
4. Performed zero-bias equilibrium initialization.
5. Applied a drain voltage of 0.05 V.
6. Swept the gate voltage from 0 V to 0.8 V.
7. Analysed the drain current versus gate voltage (Id–Vg) characteristics.

## Electrical Simulation Results

| Parameter | Value |
|---|---:|
| Source voltage (VS) | 0 V |
| Drain voltage (VDS) | 0.05 V |
| Gate voltage sweep (VGS) | 0–0.8 V |
| Drain current at VGS = 0.8 V | 3.721 µA |
| Simulation status | Completed successfully |

The simulated drain current at the final operating point (VGS = 0.8 V, VDS = 0.05 V) was **3.721 µA**.

## Project Structure

```text
TriGate-FinFET-TCAD/
│
├── README.md
├── PROJECT_INFO.md
├── .gitignore
│
├── SDE/
│   └── finfet_structure_restored.scm
│
├── SMesh/
│   └── finfet_balanced_msh.cmd
│
├── SDevice/
│   ├── finfet_fullgate_des.cmd
│   ├── finfet_lowdrain_des.cmd
│   └── finfet_idvg_des.cmd
|   |___finfet_idvg_sat_des.cmd
│
└── Plots/
    ├── finfet_plots.tcl
└── Results/
    ├── FinFET_results.txt
    └── FinFET_IdVg.png
```
## How to run

sde -e -l SDE/finfet_structure_restored.scm
snmesh SMesh/finfet_balanced
sdevice SDevice/finfet_idvg_des.cmd
svisual -batch Plots/finfet_plots.tcl

## Future Scope

- Extract threshold voltage and other important device parameters.
- Analyse electric-field and carrier-concentration distributions.
- Study the impact of fin dimensions on electrical performance.
- Investigate device behaviour under different bias conditions.

## Disclaimer

This project is intended for educational and academic purposes only. Simulation results are based on the defined device structure, doping profiles, physical models, and bias conditions used in Sentaurus TCAD. The reported values are simulation-specific and may differ from experimental or fabricated device characteristics.
## Conclusion

This project demonstrates the design and electrical characterization of a 3D Tri-Gate FinFET using Synopsys Sentaurus TCAD. It provides practical experience in semiconductor device modelling, 3D mesh generation, electrical simulation, and device performance analysis.on outputs, not measured silicon-device data.

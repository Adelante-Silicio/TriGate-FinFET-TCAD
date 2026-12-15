# 3D Tri-Gate n-FinFET TCAD Simulation

## Project Overview

This project focuses on the design and simulation of a **3D Tri-Gate n-channel FinFET** using Synopsys Sentaurus TCAD.

The device structure was created, meshed and electrically simulated to study its performance. Python was used for result analysis, parameter extraction and graph generation.

The project also includes geometry variations to understand how changes in device dimensions affect electrical characteristics.

## 1. Device Specifications

| Parameter | Value |
|---|---|
| Device Architecture | 3D Tri-Gate n-FinFET |
| Gate Length (Lg) | 40 nm |
| Fin Width (Wfin) | 10 nm |
| Fin Height (Hfin) | 40 nm |
| Gate Oxide Thickness (Tox) | 2 nm |
| Gate Material | n+ Poly-Silicon |
| Gate Thickness | 20 nm |
| Source/Drain Length | 30 nm each |
| Channel Doping | Boron, 1 × 10¹⁶ cm⁻³ |
| Source/Drain Doping | Arsenic, 1 × 10²⁰ cm⁻³ |
| Gate Doping | Arsenic, 1 × 10²⁰ cm⁻³ |

## 2. Tools and Technologies

- **Sentaurus Structure Editor (SDE):** Device structure creation.
- **Sentaurus Mesh (SMesh):** 3D mesh generation.
- **Sentaurus Device (SDevice):** Electrical simulation.
- **Sentaurus Visual (SVisual):** Device visualization and contour plots.
- **Python:** Result analysis and graph generation.
- **Libraries:** NumPy, Matplotlib and h5py.

## 3. Project Directory Structure

```text
TriGate-FinFET-TCAD/
│
├── README.md
├── PROJECT_INFO.md
├── requirements.txt
│
├── SDE/
│   └── finfet_structure_restored.scm
│
├── SMesh/
│   └── finfet_balanced3_msh.cmd
│
├── Mesh_Files/
│   ├── finfet_structure_restored_bnd.tdr
│   └── finfet_balanced3_msh.tdr
│
├── SDevice/
│   ├── finfet_fullgate_des.cmd
│   ├── finfet_lowdrain_des.cmd
│   ├── finfet_idvg_des.cmd
│   └── finfet_idvg_sat_des.cmd
│
├── Plots/
│   ├── finfet_plots.tcl
│   └── finfet_contours.tcl
│
├── Python/
│   ├── tcad_utils.py
│   ├── plot_idvg.py
│   ├── plot_tdr.py
│   ├── plot_idvg_lab.py
│   ├── metrics_nodeps.py
│   └── run_sweep.py
│
└── Results/
    ├── FinFET_results.txt
    └── *.png
```

## 4. Simulation Methodology

The simulation was carried out in the following stages.

### Step 1: Device Structure Creation

- Created the silicon fin with source, channel and drain regions.
- Added a 2 nm SiO₂ gate oxide.
- Designed the gate around the top and both sidewalls of the fin.
- Connected all three gate sections to a common gate terminal.

### Step 2: 3D Mesh Generation

- Generated a 3D mesh with approximately 46,010 elements.
- Applied doping profiles to the channel, source, drain and gate.
- Used finer mesh settings around the channel and gate oxide for better accuracy.

### Step 3: Equilibrium Simulation

Performed the initial simulation at zero bias using Poisson and coupled Poisson-electron-hole equations.

### Step 4: Id–Vg Simulation

Performed gate voltage sweeps under two drain bias conditions:

| Operating Region | Drain Voltage | Gate Voltage Range |
|---|---:|---|
| Linear Region | 0.05 V | −0.5 V to 0.8 V |
| Saturation Region | 0.8 V | −0.5 V to 0.8 V |

### Step 5: Post-Processing

Used Python scripts to analyse simulation data, extract electrical parameters and generate plots.

## 5. Physical Models

The following physical models were used in the simulation:

- Fermi statistics
- Doping-dependent mobility
- High-field saturation
- Normal-field mobility degradation
- OldSlotboom band-gap narrowing

## 6. Simulation Results

The following results were obtained from the linear-region simulation at VDS = 0.05 V.

| Parameter | Extracted Value |
|---|---:|
| Threshold Voltage (Constant Current) | −0.172 V |
| Threshold Voltage (Maximum gm) | −0.122 V |
| Minimum Subthreshold Swing | 64.8 mV/dec |
| Drain Current at VGS = −0.5 V | 1 × 10⁻¹² A |
| Drain Current at VGS = 0 V | 4 µA |
| ON Current at VGS = 0.8 V | 20 µA |
| Peak Transconductance | 41.1 µS |

**Note:** DIBL extraction is pending completion of the high-drain-voltage analysis.

## 7. Result Analysis

The simulation results show the following:

1. The minimum subthreshold swing is approximately 65 mV/dec.
2. The threshold voltage is negative, indicating normally-on behaviour at zero gate bias.
3. Drain current increases with increasing gate voltage.
4. The tri-gate structure provides electrostatic control through the top and side surfaces of the fin.
5. Current saturation at higher gate voltages is partly influenced by source and drain series resistance.

The negative threshold voltage is mainly associated with the work-function difference between the n+ polysilicon gate and the p-type channel.

## 8. Python-Based Parameter Extraction

Python scripts were developed to automatically extract the following parameters:

- Threshold Voltage (Vth)
- Subthreshold Swing (SS)
- Drain Current (Id)
- Transconductance (gm)
- ON/OFF Current Ratio (Ion/Ioff)
- Drain-Induced Barrier Lowering (DIBL)

The scripts also generate plots for electrical characterization and comparison.

## 9. Geometry Variation Studies

Different device dimensions can be tested to study their effect on electrical performance.

| Parameter | Values |
|---|---|
| Fin Width (Wfin) | 5, 7, 10, 15 nm |
| Gate Length (Lg) | 20, 30, 40, 60 nm |
| Fin Height (Hfin) | 30, 40, 50 nm |
| Oxide Thickness (Tox) | 1, 2, 3 nm |

These variations help analyse the effects of device geometry on threshold voltage, drain current and short-channel behaviour.

## 10. Future Scope

The project can be extended with the following improvements:

- Quantum confinement analysis using the density-gradient model.
- Temperature-dependent simulations.
- Gate work-function engineering to achieve positive threshold voltage.
- High-k dielectric materials such as HfO₂.
- Capacitance-voltage (C–V) analysis.
- Cut-off frequency (fT) extraction.
- Process and device variability analysis.

## 11. Conclusion

A 3D Tri-Gate n-channel FinFET was successfully designed and simulated using Synopsys Sentaurus TCAD.

The project covers device structure creation, 3D mesh generation, electrical simulation and Id–Vg characterization.

Python was used for automated result analysis and extraction of important electrical parameters. Geometry variation studies were also included to understand the impact of device dimensions on FinFET performance.

## 12. Disclaimer

This project is developed for educational and academic purposes. All results are based on TCAD simulations and depend on the device structure, doping profiles, physical models and applied bias conditions.

The simulation results represent theoretical device behaviour and may differ from measurements of fabricated silicon devices.

---

## Project Information

**Project:** 3D Tri-Gate n-FinFET TCAD Simulation  
**Domain:** Semiconductor Device Modelling and Simulation  
**Tools:** Synopsys Sentaurus TCAD and Python  
**Focus:** 3D Device Design, Electrical Characterization and Parameter Analysis

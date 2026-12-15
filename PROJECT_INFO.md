# PROJECT INFORMATION

## Design and Electrical Characterization of a 3D Tri-Gate FinFET Using Synopsys Sentaurus TCAD

## 1. Project Overview

This project focuses on designing and simulating a **3D N-channel Tri-Gate FinFET** using Synopsys Sentaurus TCAD.

A FinFET is a transistor developed to reduce leakage current and short-channel effects found in conventional planar MOSFETs.

In a Tri-Gate FinFET, the gate controls the channel from three sides: the left, right and top surfaces of the silicon fin. This improves the control of current flowing through the device.

The project includes:
- 3D device structure creation.
- Mesh generation.
- Electrical simulation.
- Id–Vg characterization.
- Extraction of important electrical parameters.
- Python-based result analysis.
- Device geometry variation studies.

## 2. Project Objectives

The main objectives are:

1. Design a 3D Tri-Gate FinFET structure.
2. Create source, channel, drain, oxide and gate regions.
3. Generate a refined 3D mesh.
4. Simulate Id–Vg characteristics at different drain voltages.
5. Extract threshold voltage, subthreshold swing, DIBL and transconductance.
6. Study the effect of device dimensions on electrical performance.
7. Visualize electron density, potential and electric field distributions.

## 3. Software and Tools

| Tool | Purpose |
|---|---|
| Synopsys Sentaurus TCAD | Device simulation |
| Sentaurus Structure Editor (SDE) | Structure creation |
| Sentaurus Mesh (SMesh) | 3D mesh generation |
| Sentaurus Device (SDevice) | Electrical simulation |
| Sentaurus Visual (SVisual) | Device visualization |
| Python 3 | Result analysis and plotting |
| NumPy, Matplotlib, h5py | Python libraries |
| Red Hat Enterprise Linux 8 | Operating system |

## 4. Device Specifications

| Parameter | Value |
|---|---|
| Device Type | N-channel Tri-Gate FinFET |
| Gate Length (Lg) | 40 nm |
| Fin Width (Wfin) | 10 nm |
| Fin Height (Hfin) | 40 nm |
| Gate Oxide Thickness | 2 nm |
| Gate Material | n+ Polysilicon |
| Gate Thickness | 20 nm |
| Source/Drain Length | 30 nm each |
| Channel Doping | Boron, 1 × 10¹⁶ cm⁻³ |
| Source/Drain Doping | Arsenic, 1 × 10²⁰ cm⁻³ |
| Gate Doping | Arsenic, 1 × 10²⁰ cm⁻³ |

**Physical Models Used:**
- Fermi statistics
- Doping-dependent mobility
- High-field velocity saturation
- Normal-field mobility degradation
- OldSlotboom band-gap narrowing

## 5. Simulation Methodology

The project was carried out in six main stages.

### Step 1: Structure Creation (SDE)

- Created the silicon fin with source, channel and drain regions.
- Added a 2 nm SiO₂ gate oxide.
- Created the polysilicon gate around the top and both sides of the fin.
- Connected all three gate sections to a common gate terminal.
- Assigned source and drain contacts.

**Script:** `SDE/finfet_structure_restored.scm`

### Step 2: Mesh Generation (SMesh)

- Defined doping profiles for the channel, source, drain and gate.
- Created mesh refinement regions around the channel and gate.
- Applied additional refinement at the Si/SiO₂ interface.
- Generated a 3D mesh containing approximately 46,010 elements.

**Script:** `SMesh/finfet_balanced3_msh.cmd`

### Step 3: Electrical Simulation (SDevice)

The device was simulated under two drain voltage conditions.

| Simulation | Drain Voltage | Gate Voltage Sweep |
|---|---:|---|
| Linear Region | 0.05 V | −0.5 V to 0.8 V |
| Saturation Region | 0.8 V | −0.5 V to 0.8 V |

The simulation included:
- Equilibrium analysis.
- Drain voltage ramp.
- Gate voltage sweep.
- Electrical current extraction.
- 3D device snapshots at selected gate voltages.

**Scripts:**
- `finfet_fullgate_des.cmd`
- `finfet_lowdrain_des.cmd`
- `finfet_idvg_des.cmd`
- `finfet_idvg_sat_des.cmd`

### Step 4: Parameter Extraction (Python)

Python scripts were used to process the simulation data and calculate important electrical parameters.

The extracted parameters include:
- Threshold Voltage (Vth)
- Subthreshold Swing (SS)
- Drain Current (Id)
- Transconductance (gm)
- ON/OFF Current Ratio (Ion/Ioff)
- Drain-Induced Barrier Lowering (DIBL)

### Step 5: Device Visualization

Sentaurus Visual and Python were used to generate:

- Electron density contours.
- Electrostatic potential contours.
- Electric field distributions.
- 3D device cross-sections.

### Step 6: Geometry Variation

Different device dimensions can be changed using the Python sweep script.

The following parameters are available for variation:

| Parameter | Values |
|---|---|
| Fin Width | 5, 7, 10, 15 nm |
| Gate Length | 20, 30, 40, 60 nm |
| Fin Height | 30, 40, 50 nm |
| Oxide Thickness | 1, 2, 3 nm |

This helps study the effect of device dimensions on electrical characteristics.

## 6. Running the Simulation

The following commands execute the main simulation flow.

### 1. Structure Creation

```bash
sde -e -l SDE/finfet_structure_restored.scm
```

### 2. Mesh Generation

```bash
cp finfet_structure_restored_bnd.tdr SMesh/
cd SMesh
snmesh finfet_balanced3_msh
```

### 3. Device Simulation

```bash
cp finfet_balanced3_msh.tdr ..
cd ../SDevice

sdevice finfet_idvg_des.cmd
sdevice finfet_idvg_sat_des.cmd
```

### 4. Result Analysis

```bash
cd ..
python Python/plot_idvg.py \
    --lin SDevice/sweep_finfet_idvg_des.plt \
    --sat SDevice/sweep_finfet_idvg_sat_des.plt \
    --out Results
```

## 7. Extracted Electrical Parameters

| Parameter | Extraction Method |
|---|---|
| Threshold Voltage (Vth) | Constant-current method and maximum-gm extrapolation |
| Subthreshold Swing (SS) | Minimum slope of Vg versus log(Id) |
| DIBL | Difference in threshold voltage at two drain biases |
| Ion | Drain current at Vg = 0.8 V |
| Ioff | Drain current at Vg = 0 V |
| Transconductance (gm) | gm = dId/dVg |

## 8. Simulation Results

The following results were obtained at a drain voltage of 0.05 V.

| Parameter | Vd = 0.05 V | Vd = 0.8 V |
|---|---:|---:|
| Vth (Constant Current) | −0.172 V | Pending |
| Vth (Maximum gm) | −0.122 V | Pending |
| Minimum SS | 64.8 mV/dec | Pending |
| Id at Vg = −0.5 V | 1 × 10⁻¹² A | Pending |
| Id at Vg = 0 V | 4 µA | Pending |
| Ion at Vg = 0.8 V | 20 µA | Pending |
| Peak gm | 41.1 µS | Pending |
| DIBL | Pending | Pending |

**Mesh Information:**
- Number of elements: 46,010
- Number of vertices: 8,865

### Key Observations

1. The device achieved a minimum subthreshold swing of approximately 64.8 mV/dec.
2. The threshold voltage is negative, indicating normally-on behaviour at zero gate voltage.
3. Drain current increases with increasing gate voltage.
4. The tri-gate structure provides good electrostatic control of the channel.
5. The current becomes less sensitive to gate voltage at higher gate voltages, partly due to source and drain series resistance.

The negative threshold voltage is mainly related to the work-function difference between the n+ polysilicon gate and the p-type channel.

A mid-gap gate material with a work function of approximately 4.6 eV can be investigated to obtain a positive threshold voltage.

## 9. Project Directory Structure

```text
TriGate-FinFET-TCAD/
│
├── README.md
├── PROJECT_INFO.md
├── requirements.txt
├── .gitignore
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
│   └── run_sweep.py
│
└── Results/
    ├── FinFET_results.txt
    └── *.png
```

## 10. Future Scope

The project can be improved by exploring:

- Quantum confinement using the density-gradient model.
- Temperature-dependent device characteristics.
- Different gate materials and work functions.
- High-k dielectric materials such as HfO₂.
- Capacitance-voltage (C–V) analysis.
- Cut-off frequency (fT) extraction.
- Self-heating effects.
- Device variability and fin-width variations.

## 11. Expected Outcomes

The project aims to provide:

- A complete 3D Tri-Gate FinFET structure.
- A refined 3D mesh.
- Id–Vg characteristics at different drain voltages.
- Extraction of important electrical parameters.
- Electron density, potential and electric field plots.
- Comparison of device performance under different geometries.

## 12. Conclusion

This project demonstrates the design and electrical characterization of a 3D Tri-Gate n-channel FinFET using Synopsys Sentaurus TCAD.

It provides practical experience in semiconductor device modelling, 3D structure creation, mesh generation, electrical simulation and Python-based result analysis.

The geometry variation study also helps understand how device dimensions influence FinFET performance.

## Disclaimer

This project is developed for educational and academic purposes. All results are based on TCAD simulations and depend on the device structure, doping profiles, physical models and applied bias conditions.

The simulation results may differ from the electrical characteristics of actual fabricated devices.

---

**Project Category:** Semiconductor Device Modelling and TCAD Simulation  
**Technology:** FinFET  
**Simulation Type:** 3D Device-Level Simulation  
**Tools:** Synopsys Sentaurus TCAD and Python

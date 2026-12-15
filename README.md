D Tri-Gate n-FinFET TCAD Simulation

This project focuses on designing and simulating a 3D Tri-Gate n-channel FinFET using Synopsys Sentaurus TCAD.

The project includes device structure creation, 3D mesh generation, electrical simulation, result analysis and geometry variations using Python.
1. Device Specifications

Parameter
	

Value

Device type
	

3D Tri-Gate n-FinFET

Gate length
	

40 nm

Fin width
	

10 nm

Fin height
	

40 nm

Gate oxide thickness
	

2 nm

Gate material
	

n+ Poly-Silicon

Gate thickness
	

20 nm

Source/Drain length
	

30 nm

Channel doping
	

Boron, 1 × 10¹⁶ cm⁻³

Source/Drain doping
	

Arsenic, 1 × 10²⁰ cm⁻³

Gate doping
	

Arsenic, 1 × 10²⁰ cm⁻³
2. Tools Used

    Sentaurus Structure Editor (SDE)

    Sentaurus Mesh (SMesh)

    Sentaurus Device (SDevice)

    Sentaurus Visual (SVisual)

    Python (NumPy, Matplotlib, h5py)

3. Project Structure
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
4. Simulation Steps

The project was completed in the following stages:

    Structure Creation: Created the silicon fin with source, channel and drain regions. Added a 2 nm SiO₂ layer and a gate covering the top and both sides of the fin.

    Mesh Generation: Generated a 3D mesh with approximately 46,010 elements. Fine meshing was used around the channel and gate oxide.

    Equilibrium Simulation: Simulated the device at zero bias to obtain its initial electrical condition.

    Linear Region Simulation: Applied a drain voltage of 0.05 V and swept the gate voltage from −0.5 V to 0.8 V.

    Saturation Region Simulation: Repeated the gate voltage sweep with a drain voltage of 0.8 V.

    Result Analysis: Used Python to plot the results and calculate important device parameters.

The physical models used include Fermi statistics, doping-dependent mobility, high-field saturation, normal-field mobility degradation and band-gap narrowing.
5. Simulation Results

The following results were obtained from the Id–Vg simulation at a drain voltage of 0.05 V.

Parameter
	

Result

Threshold voltage (constant current)
	

−0.172 V

Threshold voltage (maximum gm)
	

−0.122 V

Minimum Subthreshold Swing
	

64.8 mV/dec

Drain current at Vg = −0.5 V
	

1 × 10⁻¹² A

Drain current at Vg = 0 V
	

4 µA

ON current at Vg = 0.8 V
	

20 µA

Maximum transconductance
	

41.1 µS

Note: DIBL calculation is pending until the saturation-region results are processed.
6. Observations

    The device achieved a minimum subthreshold swing of approximately 65 mV/dec.

    The threshold voltage is negative, meaning the device is ON even at zero gate voltage.

    The drain current increases as the gate voltage increases.

    The gate controls the channel through its top and two side surfaces.

    The current becomes less sensitive to gate voltage at higher gate voltages, partly due to source and drain resistance.

The negative threshold voltage is mainly related to the work function of the n+ polysilicon gate.
7. Python-Based Analysis

Python scripts are used to automatically analyse the simulation results.

The following parameters are extracted:

    Threshold voltage (Vth)

    Subthreshold swing (SS)

    Drain current (Id)

    Transconductance (gm)

    ON/OFF current ratio (Ion/Ioff)

    Drain-Induced Barrier Lowering (DIBL)

The scripts also generate graphs for easy comparison.
8. Geometry Variations

The device dimensions can be changed to study their effect on electrical performance.

Parameter
	

Values Tested

Fin width
	

5, 7, 10, 15 nm

Gate length
	

20, 30, 40, 60 nm

Fin height
	

30, 40, 50 nm

Oxide thickness
	

1, 2, 3 nm

These variations help understand how device dimensions affect threshold voltage, drain current and short-channel effects.
9. Future Scope

The project can be extended by:

    Studying quantum confinement effects.

    Performing temperature-based simulations.

    Changing gate materials to obtain a positive threshold voltage.

    Replacing SiO₂ with high-k materials such as HfO₂.

    Studying capacitance and frequency characteristics.

    Analysing the effect of manufacturing variations.

10. Disclaimer

This project is developed for educational purposes using Synopsys Sentaurus TCAD. The results are simulation-based and may differ from actual fabricated devices.

11. Conclusion

A 3D Tri-Gate n-channel FinFET was designed and simulated using Synopsys Sentaurus TCAD.

The project covers structure creation, mesh generation, electrical simulation and Id–Vg characterization. Python was used to extract important device parameters and generate plots.

Geometry variations were also included to study how changes in device dimensions affect FinFET performance.





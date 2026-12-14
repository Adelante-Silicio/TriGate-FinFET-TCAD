# Sentaurus Visual script:  svisual -batch finfet_plots.tcl
# Only the "idvg_*" / "idvd_*" files are plotted, so the vertical ramp line is gone.

load_file idvg_lin_finfet_des.plt -name LIN
load_file idvg_sat_finfet_des.plt -name SAT
load_file idvd_vg1p0_finfet_des.plt -name D10
load_file idvd_vg0p8_finfet_des.plt -name D08
load_file idvd_vg0p6_finfet_des.plt -name D06

# ---- Id-Vg, log scale ----
create_plot -name P_log -1d
create_curve -plot P_log -dataset LIN -name "Vd=0.05V" -axisX "gate OuterVoltage" -axisY "drain TotalCurrent"
create_curve -plot P_log -dataset SAT -name "Vd=0.8V"  -axisX "gate OuterVoltage" -axisY "drain TotalCurrent"
set_axis_prop -plot P_log -axis y -scale log -title "Drain current (A)"
set_axis_prop -plot P_log -axis x -title "Gate voltage (V)"
export_view Id_Vg_log.png -plots P_log -format png -resolution 1280x720

# ---- Id-Vg, linear scale ----
create_plot -name P_lin -1d
create_curve -plot P_lin -dataset LIN -name "Vd=0.05V" -axisX "gate OuterVoltage" -axisY "drain TotalCurrent"
create_curve -plot P_lin -dataset SAT -name "Vd=0.8V"  -axisX "gate OuterVoltage" -axisY "drain TotalCurrent"
set_axis_prop -plot P_lin -axis y -scale linear -title "Drain current (A)"
set_axis_prop -plot P_lin -axis x -title "Gate voltage (V)"
export_view Id_Vg_linear.png -plots P_lin -format png -resolution 1280x720

# ---- Id-Vd family ----
create_plot -name P_vd -1d
create_curve -plot P_vd -dataset D10 -name "Vg=1.0V" -axisX "drain OuterVoltage" -axisY "drain TotalCurrent"
create_curve -plot P_vd -dataset D08 -name "Vg=0.8V" -axisX "drain OuterVoltage" -axisY "drain TotalCurrent"
create_curve -plot P_vd -dataset D06 -name "Vg=0.6V" -axisX "drain OuterVoltage" -axisY "drain TotalCurrent"
set_axis_prop -plot P_vd -axis y -title "Drain current (A)"
set_axis_prop -plot P_vd -axis x -title "Drain voltage (V)"
export_view Id_Vd_family.png -plots P_vd -format png -resolution 1280x720

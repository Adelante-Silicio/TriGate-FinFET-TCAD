# Sentaurus Visual: 3D snapshots -> PNG cut-plane contours.
#   cd SDevice ; svisual -batch ../Plots/finfet_contours.tcl
# Uses the snapshot files written by Plot(FilePrefix="snap_lin_Vg"/"snap_sat_Vg").
# NOTE: svisual option names can differ slightly between versions; if a command errors,
# check it against the Sentaurus Visual manual for your release.

set fields {eDensity ElectrostaticPotential ElectricField}
set out ../Results

foreach tdr [lsort [glob -nocomplain snap_*_des.tdr]] {
    set tag [file rootname [file tail $tdr]]
    load_file $tdr -name D_$tag

    foreach fld $fields {
        # --- longitudinal cut through the fin mid-plane (source -> drain) ---
        create_plot -dataset D_$tag -name P_${tag}_${fld}_mid
        set_field_prop -plot P_${tag}_${fld}_mid -geom D_$tag $fld
        if {$fld eq "eDensity"} { set_field_prop -plot P_${tag}_${fld}_mid -geom D_$tag -scale log eDensity }
        create_cutplane -plot P_${tag}_${fld}_mid -type y -at 0.0
        export_view $out/${tag}_${fld}_midplane.png -plots P_${tag}_${fld}_mid -format png -resolution 1280x720

        # --- cross-section across the fin, mid-gate (x = 0.050 um) ---
        create_plot -dataset D_$tag -name P_${tag}_${fld}_xs
        set_field_prop -plot P_${tag}_${fld}_xs -geom D_$tag $fld
        if {$fld eq "eDensity"} { set_field_prop -plot P_${tag}_${fld}_xs -geom D_$tag -scale log eDensity }
        create_cutplane -plot P_${tag}_${fld}_xs -type x -at 0.050
        export_view $out/${tag}_${fld}_crosssection.png -plots P_${tag}_${fld}_xs -format png -resolution 1280x720
    }
}

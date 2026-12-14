* Id-Vg, saturation (Vd = 0.8 V). Gate sweep -0.5 -> 0.8 V  (used for DIBL)
File {
    Grid    = "../finfet_balanced3_msh.tdr"
    Plot    = "finfet_idvg_sat_des.tdr"
    Current = "finfet_idvg_sat_des.plt"
    Output  = "finfet_idvg_sat_des.log"
}

Electrode {
    { Name="source" Voltage=0.0 }
    { Name="drain"  Voltage=0.0 }
    { Name="gate"   Voltage=0.0 }
}

Physics {
    Fermi
    Mobility( DopingDep HighFieldSaturation Enormal )
    EffectiveIntrinsicDensity(OldSlotboom)
}

Plot {
    eDensity hDensity
    ElectrostaticPotential ElectricField
    eCurrent/Vector hCurrent/Vector
    Doping DonorConcentration AcceptorConcentration
}

Math {
    Extrapolate
    RelErrControl
    Digits=6
    Iterations=20
    NotDamped=50
    ExtendedPrecision
    Method=ParDiSo
    Number_of_Threads=4
}

Solve {
    Coupled { Poisson }
    Coupled { Poisson Electron Hole }

    NewCurrentPrefix="ramp_"
    Quasistationary( InitialStep=0.01 Increment=1.4 MinStep=1e-6 MaxStep=0.1
        Goal { Name="gate" Voltage=-0.5 } )
        { Coupled { Poisson Electron Hole } }
    Quasistationary( InitialStep=0.01 Increment=1.4 MinStep=1e-6 MaxStep=0.05
        Goal { Name="drain" Voltage=0.8 } )
        { Coupled { Poisson Electron Hole } }

    NewCurrentPrefix="sweep_"
    Quasistationary( InitialStep=0.005 Increment=1.3 MinStep=1e-6 MaxStep=0.01
        Goal { Name="gate" Voltage=0.8 } )
        { Coupled { Poisson Electron Hole }
          Plot( FilePrefix="snap_sat_Vg" Time=(0;0.3846;0.6923;1.0) NoOverwrite ) }
}

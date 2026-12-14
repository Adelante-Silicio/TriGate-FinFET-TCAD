Title "3D FinFET Mesh"

IOControls {
    EnableSections
    InputFile = "finfet_structure_restored_bnd.tdr"   ; matches sde:save-model name
}

Definitions {

    Constant "Dop.Channel" { Species = "BoronActiveConcentration"   Value = 1e16 }
    Constant "Dop.Source"  { Species = "ArsenicActiveConcentration" Value = 1e20 }
    Constant "Dop.Drain"   { Species = "ArsenicActiveConcentration" Value = 1e20 }
    ; NEW: n+ doped poly gate (undoped poly acted like a resistive layer)
    Constant "Dop.Gate"    { Species = "ArsenicActiveConcentration" Value = 1e20 }

    Refinement "Global" {
        MaxElementSize = (0.010 0.010 0.010)
        MinElementSize = (0.002 0.002 0.002)
    }

    ; >= 4 elements across the 10 nm fin width
    Refinement "Channel" {
        MaxElementSize = (0.005 0.0025 0.004)
        MinElementSize = (0.001 0.001 0.001)
    }

    Refinement "GateRegion" {
        MaxElementSize = (0.004 0.0020 0.003)
        MinElementSize = (0.001 0.001 0.001)
    }

    ; finer mesh at Si/SiO2 interface (2 nm oxide needs >1 element)
    Refinement "SiOxInterface" {
        RefineFunction = MaxLenInt(
            Interface("Silicon","SiO2"),
            Value=0.001,
            factor=2
        )
    }
}

Placements {

    Constant "Place.Channel" { Reference = "Dop.Channel" EvaluateWindow { Element = region ["R.Channel"] } }
    Constant "Place.Source"  { Reference = "Dop.Source"  EvaluateWindow { Element = region ["R.Source"]  } }
    Constant "Place.Drain"   { Reference = "Dop.Drain"   EvaluateWindow { Element = region ["R.Drain"]   } }

    ; NEW: gate doping on all three poly regions
    Constant "Place.GateL" { Reference = "Dop.Gate" EvaluateWindow { Element = region ["R.GateLeft"]  } }
    Constant "Place.GateR" { Reference = "Dop.Gate" EvaluateWindow { Element = region ["R.GateRight"] } }
    Constant "Place.GateT" { Reference = "Dop.Gate" EvaluateWindow { Element = region ["R.GateTop"]   } }

    Refinement "GlobalPlacement" { Reference = "Global" }

    ; extended slightly into S/D so the junctions are resolved
    Refinement "ChannelPlacement" {
        Reference = "Channel"
        RefineWindow = cuboid [ (0.020 -0.005 0.000), (0.080 0.005 0.040) ]
    }

    Refinement "GatePlacement" {
        Reference = "GateRegion"
        RefineWindow = cuboid [ (0.030 -0.009 -0.002), (0.070 0.009 0.044) ]
    }

    Refinement "InterfacePlacement" {
        Reference = "SiOxInterface"
        RefineWindow = material ["Silicon"]
    }
}


; ============================================================
; 3D N-CHANNEL TRI-GATE FINFET  (FIXED VERSION)
; Sentaurus Structure Editor T-2022.03
; Units: micrometres
;
; Changes vs. original:
;  * All gate pieces (left / right / top) are tied to ONE "gate" contact
;    (before, only the top piece had a contact -> side gates were floating)
;  * Oxide corners are now filled with oxide (no poly touching the fin)
;  * No overlapping regions (independent of the boolean setting)
;  * Doping of S/D/Channel/Gate is placed in the mesh file (snmesh),
;    so it is not defined twice
; ============================================================

(sde:clear)
(sdegeo:set-auto-region-naming OFF)

; ---------------- 1. DEVICE PARAMETERS -----------------------
; For Sentaurus Workbench replace values by @Lg@, @Wfin@, ...
(define Ls    0.030)   ; source length
(define Lg    0.040)   ; gate length
(define Ld    0.030)   ; drain length

(define Wfin  0.010)   ; fin width
(define Hfin  0.040)   ; fin height
(define Tox   0.002)   ; oxide thickness
(define Tgate 0.020)   ; gate thickness

(define x0 0.000)
(define x1 Ls)
(define x2 (+ Ls Lg))
(define x3 (+ Ls Lg Ld))

(define y0 (/ Wfin -2.0))
(define y1 (/ Wfin  2.0))

(define yox0 (- y0 Tox))
(define yox1 (+ y1 Tox))

(define ygate0 (- yox0 Tgate))
(define ygate1 (+ yox1 Tgate))

(define zox   (+ Hfin Tox))
(define zgate (+ zox Tgate))

(sdegeo:set-default-boolean "ABA")

; ---------------- 2. SILICON ---------------------------------
(sdegeo:create-cuboid (position x0 y0 0.0) (position x1 y1 Hfin) "Silicon" "R.Source")
(sdegeo:create-cuboid (position x1 y0 0.0) (position x2 y1 Hfin) "Silicon" "R.Channel")
(sdegeo:create-cuboid (position x2 y0 0.0) (position x3 y1 Hfin) "Silicon" "R.Drain")

; ---------------- 3. GATE OXIDE (wraps 3 sides, no overlap) --
(sdegeo:create-cuboid (position x1 yox0 0.0)  (position x2 y0   Hfin) "SiO2" "R.OxideLeft")
(sdegeo:create-cuboid (position x1 y1   0.0)  (position x2 yox1 Hfin) "SiO2" "R.OxideRight")
(sdegeo:create-cuboid (position x1 yox0 Hfin) (position x2 yox1 zox)  "SiO2" "R.OxideTop")

; ---------------- 4. POLYSILICON GATE (wraps 3 sides) --------
(sdegeo:create-cuboid (position x1 ygate0 0.0)  (position x2 yox0   zox)   "PolySilicon" "R.GateLeft")
(sdegeo:create-cuboid (position x1 yox1   0.0)  (position x2 ygate1 zox)   "PolySilicon" "R.GateRight")
(sdegeo:create-cuboid (position x1 ygate0 zox)  (position x2 ygate1 zgate) "PolySilicon" "R.GateTop")

; ---------------- 5. CONTACTS --------------------------------
(sdegeo:define-contact-set "source" 4 (color:rgb 1 0 0) "##")
(sdegeo:define-contact-set "drain"  4 (color:rgb 0 0 1) "##")
(sdegeo:define-contact-set "gate"   4 (color:rgb 0 1 0) "##")

; source: x = 0 face, drain: x = x3 face
(sdegeo:set-contact (find-face-id (position x0 0.0 (/ Hfin 2.0))) "source")
(sdegeo:set-contact (find-face-id (position x3 0.0 (/ Hfin 2.0))) "drain")

; gate: ALL THREE poly pieces go to the SAME contact "gate"
(sdegeo:set-contact (find-face-id (position (/ (+ x1 x2) 2.0) 0.0    zgate))         "gate") ; top
(sdegeo:set-contact (find-face-id (position (/ (+ x1 x2) 2.0) ygate0 (/ Hfin 2.0)))  "gate") ; left
(sdegeo:set-contact (find-face-id (position (/ (+ x1 x2) 2.0) ygate1 (/ Hfin 2.0)))  "gate") ; right

; ---------------- 6. SAVE ------------------------------------
; writes finfet_structure_restored_bnd.tdr  (+ _bnd.cmd)
(sde:save-model "finfet_structure_restored")

; END

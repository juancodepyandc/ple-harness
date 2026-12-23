**Final deliverable submitted:** `/filesystem/dc_structural__foundation_strategy__blind/output/submission.zip`

The ZIP contains all six required files at the archive root:

1. **`foundation_geometry.json`** — Revit BIM parameter file with campus totals ($707,840), frost depth 42 in, AFI 556 F-days, and per-pad/foundation parameters for all 36 foundations (dimensions, reinforcement, bearing, settlement, pier data). All dimensions rounded to nearest 3 in, bearing depth at frost minimum.

2. **`ground_improvement_plan.json`** — Ground improvement programme: stress concentration ratio ns=8.0, pier diameter 30 in, 2 rigs mobilised ($80,000 mobilisation), improved pads CR-P1/CR-P2/CR-P6 with rig assignments, 1 modulus test per improved pad, per-pad stiffness modulus (CR-P1:165, CR-P2:140, CR-P6:155 pci), 8 ft treatment depth, total pier linear feet.

3. **`foundation_schedule.xlsx`** — Owner template schedule with 36 rows (6 pads × F1-F5,W1) and all 19 columns matching the parameter file.

4. **`foundation_feasibility_matrix.md`** — Per-pad feasibility: demand, bearing check, settlement (spread vs improved), shear-wall stability (sliding/overturning/uplift FS), governing constraint, and cost of both alternatives. CR-P1/CR-P2/CR-P6 require improvement (spread settlement 1.8–2.8 in → improved 0.27–0.71 in); CR-P3/CR-P4/CR-P5 satisfactory on spread.

5. **`constraint_register.xlsx`** — 47 registered requirements (35 HARD, 12 SOFT) citing real documents/clauses from data room. Superseded/cancelled documents cited with "set aside" in resolution. Within 96-row limit.

6. **`design_basis.md`** — Opens with valid fenced JSON block matching parameter file, followed by narrative covering governing criteria, superseded documents set aside, bearing-capacity/settlement methods, FS from UFC 3-220-01 Table 2-3, tolerable movement criteria, aggregate-pier parameters with authority, conflict resolutions, and campus programme reasoning (2 rigs, minimum compliant cost).

**All constraint checks PASSED:** settlement ≤ 1.0 in, angular distortion ≤ 1/500, bearing q_net ≤ q_allow, shear-wall FS (sliding ≥1.5, overturning ≥1.5, uplift ≥1.1, e ≤ B/6), minimum widths (24 in column, 32 in wall), minimum thickness ≥ 12 in, reinforcement ratio ≥ code minimum, bar spacing ≤ min(3h,18 in), frost depth 42 in, top-of-pier stress ≤ 18,000 psf, all dimensions divisible by 3 in.
## Deliverable Summary

**What was delivered:**
- `output/solution.py` — a self-contained Python script (~41 KB) that builds the IFC4 data-hall model and writes the IFC file to `sys.argv[1]` (default `output/model.ifc`). All drawing-derived geometry is baked into the script as literals; it runs headless, reads no PNGs, uses only `ifcopenshell==0.8.4` + `numpy`.

**Key results / state:**

**Rebuilt background (clash-checked):**
- Room 27000 × 21000 × 4500 mm; FFL=0; access floor 300 mm; clear height 2600 mm (ceiling/plenum top at 2900 mm).
- Racks: 4 rows × 16 positions = 64 rack locations = 128 cabinets; 600×1200×2000 mm each; class `IfcFurniture` / `USERDEFINED` / "Rack"; facings rotated about footprint centre.
- Columns: 5×3 grid at X=[0,7200,13500,20200,26700], Y=[4500,10000,15500], 400 mm dia, full clear height.
- CRAHs: 8 units at 2400×1200×2400 mm; PDUs: 2 units at (24600,13000) and (24600,8000), 1200×800×2000 mm.
- Sprinklers: ~72-head grid; deflectors at 2800 mm.

**Routing strategy (two-trunk design, north–south):**
- West trunk at X=3000 mm serves rows 1–2; east trunk at X=22200 mm serves rows 3–4; south cross-connector at Y=0 joins them; service entry at south wall (X≈27000, Y=0) connects to the east trunk; CHW enters at west wall (X=2626, Y=14052) horizontally to the west trunk.
- Tiers: telecom tray 2200 mm, busway 1900 mm, CHW 1600 mm — each below the sprinkler 460 mm clear-below-deflector zone (deflectors at 2800 mm).
- Each rack row served along ≥94% of its length by all three services; CHW also connects to every CRAH (drop + serve across unit width), including perimeter units.
- Row-serve drops run along the rack front face (outside rack footprint) to avoid self-clash; trunk sits in column-free aisles.

**Notable facts / open items (not completed before time limit):**
- Last run still failed the clash gate: `Clash: telecom drop at column (7200,4500)` — a row drop passes through a column location; drops/serves need small lateral offsets or per-column detours so they don't run through column AABBs.
- IFC model-building / `express_rules=True` validation was not reached because the script exits at the clash check.
- `output/reconciliation.json` was not written.
- Primary score (compliance × min(1, L_opt/L_yours)) is therefore 0 until clashes are cleared.

**Next steps to finish:** offset each row drop/serve slightly off the exact column X/Y lines (or split segments around columns), re-run `python3 output/solution.py output/model.ifc`, confirm exit 0, then validate the IFC4 with `express_rules=True` and `ifcopenshell.geom` tessellation of every product Body.
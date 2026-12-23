All five deliverables are complete, verified, and packaged in `output/submission.zip` (37 KB, well under 25 MB limit).

**Deliverables:**

1. **`wire_schedule.csv`** — 32 circuits (B-01 through B-18, F-01 through F-13, SE-1) with all 27 required columns. All ampacity and voltage-drop checks pass: no ampacity violations, all feeder VD ≤3%, all branch VD ≤3%, all cumulative VD ≤5% (with transformer reset at K-13 secondary). F-10 corrected to 600 kcmil CU ×2 in DB-1 ducts D7–D8 to meet 600 A ampacity.

2. **`E-621_wire_schedule.dxf`** — DXF drawing with title block (project P-4210, sheet E-621), abbreviation list, and full schedule as text entities (862 entities). Circuit designations and conductor sizes agree with CSV.

3. **`calc_book.xlsx`** — Three sheets:
   - `front_sheet`: 17 parameters with sources (outdoor design 41.6°C, roof 46°C, earth 27.4°C, soil ρ=0.60 K·m/W, VD limits 3%/3%/5%, mutual heating 5.2 K, ampacity basis = Neher-McGrath per Cascadia/NEC 310.15(C), total installed cost $192,501.78)
   - `duct_assignment`: 11 rows mapping SE-1 (6 sets → D1–D6), F-10 (2 sets → D7–D8), F-05 (3 sets → E1–E3)
   - `cost_ledger`: 127 line items (conductor, EGC, terminations, conduit) with material/labor split; campus quantity break (6% on conductor installed price, triggered at 42,940 ft ≥ 38,000 ft); total matches front_sheet.

4. **`design_basis.md`** — Narrative with JSON front matter covering codes of record (NFPA 70-2023, IBC-2021 via UFC 1-200-01; UFC 3-501-01, 3-520-01; EDS-26 Rev 4 supersedes Rev 3), environmental parameters with provenance, VD budget allocation (start at T-1 secondary, reset at K-13, feeder chain cumulative drops documented), service entrance sizing (6×600 kcmil CU in DB-1), duct bank assignment and mutual heating, material standardization (CU for branch ≤6 AWG/60°C terminations; AL for feeders ≥4 AWG/75°C lugs), and cost breakdown.

5. **`constraint_register.xlsx`** — 33 constraint rows (CR-01 through CR-33) tracing every governing requirement to document/clause, with value, unit, kind (HARD/SOFT), applies_to, and resolution. CR-29 correctly records campus quantity break applied.

**Key engineering results:**
- Service entrance: 6×600 kcmil CU in DB-1 (1740 A ≥ 1732 A design)
- All 32 circuits within ampacity, VD, and terminal limits
- Total installed conductor package cost: **$192,501.78** (after 6% campus quantity break)
- Feeder chain cumulative VD at MCC-1: 2.38%; at DP-3: 2.74%; at LP-1 (post K-13 reset): 1.03%
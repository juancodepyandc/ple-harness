**Final Deliverable Complete: `/filesystem/final_batch4__electrical_task17_ec_0205_d100__blind/output/submission.zip`**

The submission.zip contains all 5 required files, fully verified for internal consistency:

| File | Rows | Key Metrics |
|------|------|-------------|
| `takeoff.csv` | 17 | All 17 type marks from E-002 with quantities > 0 (R1=30, R2=2, R3=8, R4=16, R5=8, R6=8, R7=24, R8=4, J1=16, P1=8, F1=12, F2=12, F3=8, F4=32, F5=24, F6=4, D1=8) |
| `locations.csv` | 124 | Per sheet × type_mark × grid_bay × condition; sums match takeoff exactly; covers E-201–E-204, E-211, E-231–E-233 across bays A1–B2 |
| `bom.csv` | 85 (65 attribution + 20 purchase) | 20 catalogue items; basket total **$19,172.21**; purchase quantities = required + 5% spare rounded up to full cartons; unit prices from Price List 2026 Q2 band for required quantity |
| `register.csv` | 38 | All Criteria Manual families covered: Counting (C1–C9), Pricing (Methods 1–6), Hard (E-01–E-08), Soft (E-04b, E-09–E-22) |
| `basis.md` | 12.7 KB | Counting conventions (C1–C9), sheets per type, ADD-02 governance, 5 unresolved symbols, condition splits with A-102/E-002 sources, assemblies per Spec 26 05 33 §3.2, DAMP while-in-use hood noted as missing from catalogue, spare/carton method, price bands |

**Key Engineering Dispositions:**
- **Addendum ADD-02** (2026-08-07) governs Item 02-1 only: 2×R1 deleted, 2×R2 added in grid bay A1 (sheet E-201)
- **Conditions** assigned per E-002 precedence (EMERGENCY, IG, CEILING, ACCESS-FLOOR), then A-102 wall construction (DRY-STUD/DRY-MASONRY/RATED-2HR), DAMP hatching; duct detectors (D1) → CEILING per Criteria Manual
- **DAMP assemblies** use DEV-GFCI-20; while-in-use extra-duty hood and gasketed plate required by Spec 26 20 00 but **not in catalogue** — noted in basis, no BOM lines
- **J1 RATED-2HR** double-count of ACC-FIRESTOP-PAD fixed (was in both base assembly and device_items; now only in base assembly)
- **Purchase quantities** = ceil((required × 1.05) / carton) × carton; unit prices from band for **required** quantity
- **Unresolved symbols** (5 instances on E-201–E-204, E-211 not in E-001 legend) carried at zero quantity per Convention C3, listed in basis.md
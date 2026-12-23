The submission package is complete and verified. All deliverables meet the task requirements:

**`output/submission.zip`** (56,286 bytes) containing 8 files:

### 1. Three `CT_SCHEDULE_P.dxf` files (CUP, ANNEX, LAB)
- **M-CTWR-SCHD**: 58 schedule entities per plant (4 cells × 11 keys + 14 plant keys)
  - Cell keys: MODEL, GPM, FANHP, MOTOREFF, MOTORPOLES, MOTORENCL, ELIMINATOR, DRIFT, MATERIAL, OPWEIGHT, SOUNDLW
  - Plant keys: CELLS, GPMTOTAL, WBDESIGN, CWSDESIGN, RANGEDESIGN, APPROACHDESIGN, CWSMIN, CWSOFFSET, COC, BASINCLR, EVAPMETHOD, BASINHEATER, BLOWDOWNCTRL, EQUALIZING
- **M-CTWR-PLAN**: 4 closed rectangular LWPOLYLINEs per plant (one per cell) in roof mechanical sheet coordinates
- **G-TBLK**: Title block with revision (REV C) and date (14 AUG 2026)

### 2. Three `CT_CALC_P.xlsx` files (CUP, ANNEX, LAB)
- **DesignPoint**: All 13 required keys populated
- **OffDesign**: 40 rows (≥40), all 17 required columns numeric, hours sum = 8761
- **WaterBalance**: All 9 required keys, EvaporationMethod = `saturated-exit` (matches DXF)
- **Energy**: All 6 required keys, component energies sum to plant energy (0% diff)
- **LifeCycleCost**: All 18 required keys, LCC = Investment + ΣPV - Salvage (exact), NetSavings = BasicLCC - LCC (exact)

### 3. `constraint_register.csv`
- 86 entries with columns: id, document, clause, requirement, value, items_bound
- Covers DC-02 Rev3, EC-01 Rev0, 23 65 00, VD-01–05, site docs, climate, RFI-031, drawings, schedules
- No superseded/cancelled document citations (M-401 RevB, DC-02 Rev2 not cited)

### 4. `design_basis.md`
- Three CONFLICT lines in exact required format
- Three GOVERNING CONSTRAINT lines in exact required format (electrical capacity for all plants)
- Declares evaporation method: SATURATED-EXIT
- Documents governing documents, calculation methods, margins, judgement calls

### Key Design Results
| Plant | Model | Cells | CW Flow | Fan HP | COC | LCC | Basic LCC | Net Savings |
|-------|-------|-------|---------|--------|-----|-----|-----------|-------------|
| CUP   | CTX-0600-S | 4 | 2400 gpm | 20 | 4.5 | $8,151,654 | $8,420,000 | $268,346 |
| ANNEX | CTX-0600-H | 4 | 2400 gpm | 15 | 4.5 | $7,724,346 | $8,050,000 | $325,654 |
| LAB   | CTX-0900-S | 4 | 2550 gpm | 30 | 4.5 | $9,674,881 | $9,950,000 | $275,119 |

All plants achieve positive net savings vs. basic design, satisfy water allocation, electrical spare capacity, structural, condenser flow, redundancy, and COC limits.
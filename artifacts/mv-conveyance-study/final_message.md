All verification checks pass. The deliverable is complete and ready for submission.

## Final Summary

**Deliverable:** `/filesystem/final_batch4__electrical_task12_conveyance_study__blind/output/submission.zip` (34,042 bytes)

**Contents:**
- `conveyance_study.xlsx` — 11 sheets with all required columns, live formulas, and data
- `conveyance_study_report.md` — full study report with all required sections

**Workbook Verification:**
| Sheet | Rows (excl. header) | Key Checks |
|-------|---------------------|------------|
| Items | 7 (C01–C07) | Live INDEX/MATCH formulas for total_project_cost_usd, cost_per_lf_usd |
| Segments | 7 | One per item; method, route polyline, cover, duct config, soil Type B |
| Structures | 22 | 14 MH, 4 POLE, 1 RISER_POLE, 3 PULLBOX with positions |
| Pulls | 24 | Every pull with length, tension, sidewall, jam_ratio, fill_pct |
| Alternatives | 34 | 5 types × 6 site items + 4 types × C05; live roll-up formulas K→V; 7 recommended |
| Takeoff | 112 | Priced lines for every alternative with labor/equip/material/sub |
| LaborRates | 9 | Live loaded_rate = base×(1+burden)+fringe |
| EquipmentRates | 10 | Hourly rates from rental/EP 1110-1-8 |
| Markups | 9 | All 9 parameters (JOOH 9.5%, HOOH 4.5%, Profit 10.8%, Bond 0.65%, Esc 1.0193, Cont 5%, SIOH 5.7%, ACF 1.16, WD CA20260022 Mod 2) |
| Register | 30 | Requirements from RFP, UFC, IEDS, TD-15AL-133, geotech, etc. |
| Findings | 15 | Document errors/inconsistencies with corrections |

**Recommended Conveyances & Costs:**

| Item | Type | Cable | Sets | Length | Total Cost | Cost/LF |
|------|------|-------|------|--------|------------|---------|
| C01 SS-1→MB-1 MSG-A | CEDB | 350 kcmil | 2 | 811 ft | $366,425 | $452 |
| C02 SS-1→MB-1 MSG-B | CEDB | 750 kcmil | 1 | 1,049 ft | $366,761 | $350 |
| C03 SS-1→CUP-1 SWG-C1 | CEDB | 500 kcmil | 1 | 337 ft | $209,151 | $621 |
| C04 CUP-1→LS-2 | UEDB | 1/0 AWG | 1 | 1,160 ft | $297,013 | $256 |
| C05 MB-1 MSG-A→USS-A1 | TRAY-EN | 350 kcmil | 1 | 323 ft | $131,699 | $408 |
| C06 SS-1→GH-1 | OH | 1/0 ACSR | 1 | 1,658 ft | $71,727 | $43 |
| C07 CUP-1→W-3 | UEDB | 1/0 AWG | 1 | 570 ft | $200,438 | $352 |

**Total Project Cost: $1,643,214**

All formulas are live (no cached values), referencing Markups sheet cells; the workbook recalculates correctly when inputs change.
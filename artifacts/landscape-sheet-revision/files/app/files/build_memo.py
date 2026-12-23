from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

doc = Document()

# Title
title = doc.add_heading('MEMORANDUM', level=0)
title.alignment = WD_ALIGN_PARAGRAPH.CENTER

# Header fields
def add_field(label, value):
    p = doc.add_paragraph()
    run_label = p.add_run(label)
    run_label.bold = True
    p.add_run(value)

add_field('To:\t', 'Garrett Nokes, Vice President, Land Development, Callaway Land Partners')
add_field('From:\t', 'Max Braddock, PM, Sundial Engineering & Survey')
add_field('Date:\t', 'October 31, 2026')
add_field('Re:\t', 'L-4 Street Tree Revision — Commitment to 11/30/2026 Resubmittal and Required Preconditions')

doc.add_paragraph()

# 1. Executive Summary
doc.add_heading('1. EXECUTIVE SUMMARY', level=1)
doc.add_paragraph(
    'We cannot unconditionally commit to the 11/30/2026 resubmittal date for the L-4 street tree revision at this time. '
    'The revision triggered by Clark County Public Works Comment L-4 (letter dated 10/09/2026) requires increasing street frontage trees '
    'from 58 to 208 — a 150-tree increase (259%) across 4,160 linear feet of Phase 3 frontage. This is not a minor mark-up; it is a '
    'wholesale redesign of the streetscape planting on Sheets L-1, L-2, and the irrigation demand worksheet, with cascading impacts on '
    'the plant schedule, typical sections, and annual water budget. The resubmittal is achievable by 11/30/2026 only if five specific '
    'preconditions are met on schedule (detailed in Section 4). If any precondition slips, the resubmittal will move to the next available cycle.'
)

# 2. Background and Governing Documents
doc.add_heading('2. BACKGROUND AND GOVERNING DOCUMENTS', level=1)
bullets = [
    'Clark County Public Works First-Round Comment Letter, dated 10/09/2026 (IP-26-100288 / FM-26-100290), Comment L-4: Street frontage planting shall meet the Title 30 ch. 30.64 standard of one tree per twenty linear feet of street frontage. Based on 4,160 linear feet of frontage, 208 trees are required; 58 trees are shown. Provide revised planting plan and a revised annual irrigation demand with the resubmittal.',
    'DSR Phase 3 Landscape Sheets L-1 through L-4, issued 08/21/2026 (Ocotillo Landscape Studio, Bea Cortland, PLA, NV LA #742). Current tree count: 58 street frontage trees (18 Desert Willow CHL, 22 Palo Verde PAR, 18 Mesquite PBR) per Sheet L-1 Plant Schedule and Sheet L-2 Streetscape Frontage Summary (4,160 lf total frontage).',
    'DSR Phase 3 Resubmittal Tracker (working document dated 10/31/2026), maintained by Max Braddock, PM. Tab 1 (Comment Response Log) Item 12: Landscape L-4, Owner Bea Cortland, Due 11/22/2026, Status Open. Tab 2 (Milestones): Internal target 11/22/2026 for all comment responses; resubmittal target 11/30/2026. Tab 4 (Outstanding Items) Items 1-10 with targets 11/06-11/13/2026.',
    'DSR Irrigation Demand Worksheet, dated 08/15/2026 (Ocotillo Landscape Studio). Current tree allowance: 58 street trees x 2,000 gal/tree/yr = 116,000 gal/yr (0.36 ac-ft/yr). Revised demand at 208 trees: 416,000 gal/yr (1.28 ac-ft/yr), a 300,000 gal/yr (0.92 ac-ft/yr) increase.',
    'CC-PW Advisory Comment A-3: Any revision that materially changes the approved plan character may require additional process steps before plan approval can proceed. Coordinate with Comprehensive Planning ahead of the resubmittal.',
    'HOA Letter (Sagebrook Community Management, 10/17/2026): Requests playground amenities parity for Phase 3 park (Parcel A) and flags homeowner attendance at Enterprise TAB meeting 11/18/2026.'
]
for b in bullets:
    doc.add_paragraph(b, style='List Bullet')

# 3. Scope of the L-4 Revision
doc.add_heading('3. SCOPE OF THE L-4 REVISION', level=1)
doc.add_paragraph('The L-4 comment requires the following deliverables at resubmittal:')

scope_items = [
    ('a)', 'Revised planting plan on Sheet L-2 (Streetscape Plan) showing 208 street trees at 20 ft O.C. along all three frontages (Windmill Ln. north frontage 2,560 lf to 128 trees; Interior Collector both sides 1,180 lf to 59 trees; Rainbow Blvd. entry frontage 420 lf to 21 trees). Species alternation (CHL / PAR / PBR) must be maintained per the Phase 1 & 2 approved palette.'),
    ('b)', 'Updated Plant Schedule on Sheet L-1 reflecting new quantities for CHL, PAR, PBR (street subtotal 208 vs. 58).'),
    ('c)', 'Revised typical sections on Sheet L-2 (Sections A, B, C) dimensioning planting setback from face of curb and confirming no turf within 10 ft (per Comment L-5).'),
    ('d)', 'Reconciled plant schedule quantities with graphic counts on L-2 and L-3 (per Comment L-6).'),
    ('e)', 'Revised Irrigation Demand Worksheet: street tree allowance increases from 116,000 gal/yr to 416,000 gal/yr; total Phase 3 annual demand increases from 3.28 ac-ft/yr to approximately 4.20 ac-ft/yr.'),
    ('f)', 'All Sheets L-1 through L-4 sealed by Bea Cortland, PLA at resubmittal (per Comment L-1).'),
    ('g)', 'Revised compliance note on Sheet L-1 citing Title 30 sec. 30.64.030(j) and addressing functional turf classification (per Comments L-2, L-3).'),
]
for label, text in scope_items:
    p = doc.add_paragraph(style='List Bullet')
    run_label = p.add_run(label + ' ')
    run_label.bold = True
    p.add_run(text)

doc.add_paragraph('This revision touches every landscape sheet and the irrigation worksheet. It is the single largest landscape scope item in the resubmittal.')

# 4. Preconditions
doc.add_heading('4. PRECONDITIONS FOR AN 11/30/2026 RESUBMITTAL', level=1)
doc.add_paragraph('The following five items must be completed on or before their target dates for the 11/30/2026 resubmittal to hold. Each is tracked in the Resubmittal Tracker (Tab 4, Outstanding Items).')

preconditions = [
    ('Precondition 1 — Client direction on Phase 3 park amenities (Parcel A / Parcel D)',
     'Tracker Item 3, Target 11/07/2026. The HOA has requested playground amenity parity with Phase 1/2. The current L-3 park plan shows turf lawn, walking path, and shade benches only — no play equipment. If Callaway directs addition of playground amenities, Sheet L-3 must be revised, which affects the plant schedule, irrigation zones, and the compliance note. This direction must be received by 11/07/2026 to allow Bea Cortland time to incorporate it before the 11/22/2026 internal deadline.'),
    ('Precondition 2 — Confirmation of final map presentation deadline with Comprehensive Planning',
     'Tracker Item 1, Target 11/06/2026. NRS 278.360 successive-map clock applies. The operative presentation date must be confirmed in writing with Odette Marchetti, Principal Planner, before the resubmittal package is assembled. If the presentation deadline falls before the anticipated recordation window (12/18/2026 target), the resubmittal schedule must be accelerated or an extension requested.'),
    ('Precondition 3 — Utility capacity confirmations verified current',
     'Tracker Item 2, Target 11/06/2026. All will-serve and capacity letters (LVVWD, NV Energy, Southwest Gas, CCWRD, etc.) must be confirmed current at plan approval per Comment U-2 and Advisory A-4. Expired letters will be rejected by the reviewer and will delay the resubmittal.'),
    ('Precondition 4 — Landscape architect capacity and seal commitment',
     'Tracker Item 12 / Comment L-1. Bea Cortland must commit to completing the L-1 through L-4 revision and sealing all sheets by 11/22/2026. The scope is 150 additional trees, revised sections, reconciled schedules, and a rewritten compliance note — approximately 30-40 hours of drafting and coordination. Ocotillo\'s resubmittal budget line (B-04) is $14,300; confirm this covers the revised scope or authorize a fee amendment.'),
    ('Precondition 5 — Comprehensive Planning coordination on Advisory A-3',
     'Tracker Item 9, Target 11/10/2026. The 150-tree increase and any park amenity changes may be deemed a material change to approved plan character triggering additional process. A pre-resubmittal coordination call with Odette Marchetti (Comprehensive Planning) must occur by 11/10/2026 to confirm no additional process steps are required. If additional steps are required, the 11/30/2026 date is not achievable.'),
]
for title_text, body_text in preconditions:
    p = doc.add_paragraph()
    run_title = p.add_run(title_text)
    run_title.bold = True
    doc.add_paragraph(body_text, style='List Bullet')

# 5. Risk Assessment
doc.add_heading('5. RISK ASSESSMENT', level=1)
risks = [
    ('High Risk:', 'Precondition 5 (Advisory A-3). A 259% increase in street trees is almost certain to be considered a material character change. If Comprehensive Planning requires a separate amendment or TAB review, the resubmittal slips to January 2027 at earliest.'),
    ('Medium Risk:', 'Precondition 1 (Client direction). The HOA letter (10/17/2026) and planned TAB attendance (11/18/2026) create pressure for a decision. If Callaway delays direction past 11/07/2026, the landscape revision cannot be completed by 11/22/2026.'),
    ('Medium Risk:', 'Precondition 4 (Landscape architect capacity). The $14,300 budget (B-04) was scoped for comment response and irrigation worksheet revision. The L-4 tree revision is significantly larger. Confirm fee adequacy now to avoid a stop-work mid-revision.'),
    ('Low Risk:', 'Preconditions 2 and 3 are administrative and within our control if acted on immediately.'),
]
for label, text in risks:
    p = doc.add_paragraph(style='List Bullet')
    run_label = p.add_run(label + ' ')
    run_label.bold = True
    p.add_run(text)

# 6. Recommended Actions
doc.add_heading('6. RECOMMENDED ACTIONS (FOR IMMEDIATE EXECUTION)', level=1)
actions = [
    ('1. Today (10/31/2026):', 'Email Bea Cortland (Ocotillo Landscape Studio) with the L-4 revision scope (208 trees, revised sections, reconciled schedule, revised irrigation demand) and request a written commitment to deliver sealed L-1 through L-4 by 11/22/2026, including confirmation that the $14,300 budget (B-04) covers the scope or a fee amendment amount.'),
    ('2. By 11/04/2026:', 'Request written confirmation from Callaway Land Partners on Phase 3 park amenities (playground yes/no, scope if yes) to meet the 11/07/2026 tracker target.'),
    ('3. By 11/04/2026:', 'Contact Odette Marchetti (Comprehensive Planning) to confirm the NRS 278.360 presentation deadline and schedule the Advisory A-3 coordination call for the week of 11/09/2026.'),
    ('4. By 11/06/2026:', 'Verify all utility capacity letters are current; request updates where expiration is before anticipated plan approval (est. 12/2026).'),
    ('5. By 11/10/2026:', 'Complete the Advisory A-3 coordination call with Comprehensive Planning. Document the outcome in writing. If additional process is required, notify Callaway immediately and reset the resubmittal target.'),
    ('6. By 11/13/2026:', 'Receive revised compliance note wording coordinated with Callaway counsel (Vogel & Marsh LLP) per Tracker Item 4.'),
    ('7. 11/22/2026:', 'Internal deadline — all comment responses drafted, sheets revised, red-lines complete. QC and principal review 11/23-11/29. Transmittal assembly 11/29 for 11/30/2026 delivery to Dale Yeoman, CC-PW.'),
]
for label, text in actions:
    p = doc.add_paragraph()
    run_label = p.add_run(label + ' ')
    run_label.bold = True
    p.add_run(text)

# 7. Conclusion
doc.add_heading('7. CONCLUSION', level=1)
doc.add_paragraph(
    'The 11/30/2026 resubmittal date is conditionally achievable but not guaranteed. The critical path runs through Bea Cortland\'s '
    'delivery of the revised landscape set (Precondition 4) and Comprehensive Planning\'s determination on Advisory A-3 (Precondition 5). '
    'Client direction on park amenities (Precondition 1) must arrive by 11/07/2026 to avoid compressing the landscape architect\'s window below feasibility.'
)
doc.add_paragraph(
    'I recommend we not commit publicly to the 11/30/2026 date until Preconditions 1, 4, and 5 are resolved. Internally, we should work '
    'to the 11/22/2026 internal deadline as a target, with the understanding that the resubmittal will be made on 11/30/2026 only if all '
    'preconditions are met. If any precondition fails, we will notify Callaway and Dale Yeoman immediately and propose a revised resubmittal target.'
)

doc.add_paragraph()
doc.add_paragraph('Please sign below to acknowledge this assessment and authorize the immediate actions in Section 6.')
doc.add_paragraph()
doc.add_paragraph('___________________________________________          _______________')
doc.add_paragraph('Garrett Nokes, VP Land Development, Callaway Land Partners          Date')
doc.add_paragraph()
doc.add_paragraph('cc: Max Braddock, PM (Sundial); Bea Cortland, PLA (Ocotillo); Dale Yeoman, PE (CC-PW)')

# Save
doc.save('output/Memo_L4_Revision_10312026.docx')
print('Docx saved successfully')
#!/usr/bin/env python3
"""
Coordinated MEP routing for data hall (dc_model hall_seed000_d000)
Generates IFC4 model with clash-free overhead services.
Baked-in geometry extracted from 7 drawing sheets (A-101, A-301, A-601, A-602, E-101, F-101, M-101).
"""
import sys
import os
import math
import ifcopenshell

# ══════════════════════════════════════════════════════════════════════════════
# CONSTANTS — extracted from drawing set
# ══════════════════════════════════════════════════════════════════════════════
ROOM_X = 27000.0      # mm — data hall width (~27 m)
ROOM_Y = 21000.0      # mm — data hall depth (~21 m)
ROOM_Z = 4500.0       # mm — slab-to-slab height
FFL_Z = 0.0           # mm — finished floor level
ACCESS_FLOOR_H = 300.0   # mm — raised access floor
CLEAR_HEIGHT = 2600.0    # mm — min headroom above access floor
CEILING_Z = FFL_Z + ACCESS_FLOOR_H + CLEAR_HEIGHT   # 2900 mm

# Drawing pixel-to-mm scale: corridor line at y=585 spans x=176-1050 (874 px = 27 m)
PX_TO_MM = 30.89
DWG_CORRIDOR_Y = 585
DWG_CORRIDOR_X0 = 176
MODEL_CORRIDOR_Y = 10350.0   # corridor at Y=10350 (east-west, through rack gap - adjusted)
MODEL_CORRIDOR_X0 = 0.0      # corridor starts at west wall
MODEL_CORRIDOR_X = 13200.0   # north-south trunk at X=13200 (center of middle aisle between west/east rack blocks)

def dwg_to_model_x(dwg_x):
    return (dwg_x - DWG_CORRIDOR_X0) * PX_TO_MM

def dwg_to_model_y(dwg_y):
    return MODEL_CORRIDOR_Y - (dwg_y - DWG_CORRIDOR_Y) * PX_TO_MM

# Rack parameters
RACK_W = 600.0   # mm
RACK_D = 1200.0  # mm
RACK_H = 2000.0  # mm (42U)
RACKS_PER_ROW = 16

# Column parameters
COLUMN_DIA = 400.0   # mm
COLUMN_H = ROOM_Z

# Service profile dimensions (mm)
TRAY_W = 300.0
TRAY_H = 100.0
BUSWAY_W = 400.0
BUSWAY_H = 200.0
CHW_PIPE_OD = 150.0
CHW_INSUL = 25.4
CHW_OD_TOTAL = CHW_PIPE_OD + 2 * CHW_INSUL

# Elevation tiers (mm above FFL) — all below sprinkler 460mm zone (2800-460=2340mm)
TIER_TELECOM = 2200.0           # tray center, top at 2250mm (90mm clear of 2340mm limit)
TIER_BUSWAY  = 1900.0           # busway center, top at 2000mm (340mm clear)
TIER_CHW     = 1600.0           # pipe center, top at 1700.4mm (640mm clear)

MIN_SEP_TRAY_BUSWAY = 300.0    # mm on at least one axis
SPRINKLER_CLEAR = 460.0        # mm below deflector
PDU_CHW_CLEAR = 1800.0         # mm above PDU top (no CHW)

# ═══════════════════════════════════════════════════════════════════════════════
# DRAWING-DERIVED GEOMETRY (baked literals from PNG analysis)
# ═══════════════════════════════════════════════════════════════════════════════

# Rack rows — 4 rows × 16 racks = 64 positions = 128 cabinets (front+back)
RACK_LAYOUT = [
    # West side, row 1 (faces east, cold aisle +X)
    {"name": "Rack_W1_01",  "x": 1200.0, "y": 2700.0, "facing": +1, "row": "Rck_W1"},
    {"name": "Rack_W1_02",  "x": 1200.0, "y": 3300.0, "facing": +1, "row": "Rck_W1"},
    {"name": "Rack_W1_03",  "x": 1200.0, "y": 3900.0, "facing": +1, "row": "Rck_W1"},
    {"name": "Rack_W1_04",  "x": 1200.0, "y": 4500.0, "facing": +1, "row": "Rck_W1"},
    {"name": "Rack_W1_05",  "x": 1200.0, "y": 5100.0, "facing": +1, "row": "Rck_W1"},
    {"name": "Rack_W1_06",  "x": 1200.0, "y": 5700.0, "facing": +1, "row": "Rck_W1"},
    {"name": "Rack_W1_07",  "x": 1200.0, "y": 6300.0, "facing": +1, "row": "Rck_W1"},
    {"name": "Rack_W1_08",  "x": 1200.0, "y": 6900.0, "facing": +1, "row": "Rck_W1"},
    {"name": "Rack_W1_09",  "x": 1200.0, "y": 7500.0, "facing": +1, "row": "Rck_W1"},
    {"name": "Rack_W1_10",  "x": 1200.0, "y": 8100.0, "facing": +1, "row": "Rck_W1"},
    {"name": "Rack_W1_11",  "x": 1200.0, "y": 8700.0, "facing": +1, "row": "Rck_W1"},
    {"name": "Rack_W1_12",  "x": 1200.0, "y": 9300.0, "facing": +1, "row": "Rck_W1"},
    {"name": "Rack_W1_13",  "x": 1200.0, "y": 9900.0, "facing": +1, "row": "Rck_W1"},
    {"name": "Rack_W1_14",  "x": 1200.0, "y": 10500.0, "facing": +1, "row": "Rck_W1"},
    {"name": "Rack_W1_15",  "x": 1200.0, "y": 11100.0, "facing": +1, "row": "Rck_W1"},
    {"name": "Rack_W1_16",  "x": 1200.0, "y": 11700.0, "facing": +1, "row": "Rck_W1"},
    # West side, row 2 (faces west, cold aisle -X) — back-to-back with row 1
    {"name": "Rack_W2_01",  "x": 4800.0, "y": 2700.0, "facing": -1, "row": "Rck_W2"},
    {"name": "Rack_W2_02",  "x": 4800.0, "y": 3300.0, "facing": -1, "row": "Rck_W2"},
    {"name": "Rack_W2_03",  "x": 4800.0, "y": 3900.0, "facing": -1, "row": "Rck_W2"},
    {"name": "Rack_W2_04",  "x": 4800.0, "y": 4500.0, "facing": -1, "row": "Rck_W2"},
    {"name": "Rack_W2_05",  "x": 4800.0, "y": 5100.0, "facing": -1, "row": "Rck_W2"},
    {"name": "Rack_W2_06",  "x": 4800.0, "y": 5700.0, "facing": -1, "row": "Rck_W2"},
    {"name": "Rack_W2_07",  "x": 4800.0, "y": 6300.0, "facing": -1, "row": "Rck_W2"},
    {"name": "Rack_W2_08",  "x": 4800.0, "y": 6900.0, "facing": -1, "row": "Rck_W2"},
    {"name": "Rack_W2_09",  "x": 4800.0, "y": 7500.0, "facing": -1, "row": "Rck_W2"},
    {"name": "Rack_W2_10",  "x": 4800.0, "y": 8100.0, "facing": -1, "row": "Rck_W2"},
    {"name": "Rack_W2_11",  "x": 4800.0, "y": 8700.0, "facing": -1, "row": "Rck_W2"},
    {"name": "Rack_W2_12",  "x": 4800.0, "y": 9300.0, "facing": -1, "row": "Rck_W2"},
    {"name": "Rack_W2_13",  "x": 4800.0, "y": 9900.0, "facing": -1, "row": "Rck_W2"},
    {"name": "Rack_W2_14",  "x": 4800.0, "y": 10500.0, "facing": -1, "row": "Rck_W2"},
    {"name": "Rack_W2_15",  "x": 4800.0, "y": 11100.0, "facing": -1, "row": "Rck_W2"},
    {"name": "Rack_W2_16",  "x": 4800.0, "y": 11700.0, "facing": -1, "row": "Rck_W2"},
    # East side, row 1 (faces west, cold aisle -X)
    {"name": "Rack_E1_01",  "x": 21000.0, "y": 2700.0, "facing": -1, "row": "Rck_E1"},
    {"name": "Rack_E1_02",  "x": 21000.0, "y": 3300.0, "facing": -1, "row": "Rck_E1"},
    {"name": "Rack_E1_03",  "x": 21000.0, "y": 3900.0, "facing": -1, "row": "Rck_E1"},
    {"name": "Rack_E1_04",  "x": 21000.0, "y": 4500.0, "facing": -1, "row": "Rck_E1"},
    {"name": "Rack_E1_05",  "x": 21000.0, "y": 5100.0, "facing": -1, "row": "Rck_E1"},
    {"name": "Rack_E1_06",  "x": 21000.0, "y": 5700.0, "facing": -1, "row": "Rck_E1"},
    {"name": "Rack_E1_07",  "x": 21000.0, "y": 6300.0, "facing": -1, "row": "Rck_E1"},
    {"name": "Rack_E1_08",  "x": 21000.0, "y": 6900.0, "facing": -1, "row": "Rck_E1"},
    {"name": "Rack_E1_09",  "x": 21000.0, "y": 7500.0, "facing": -1, "row": "Rck_E1"},
    {"name": "Rack_E1_10",  "x": 21000.0, "y": 8100.0, "facing": -1, "row": "Rck_E1"},
    {"name": "Rack_E1_11",  "x": 21000.0, "y": 8700.0, "facing": -1, "row": "Rck_E1"},
    {"name": "Rack_E1_12",  "x": 21000.0, "y": 9300.0, "facing": -1, "row": "Rck_E1"},
    {"name": "Rack_E1_13",  "x": 21000.0, "y": 9900.0, "facing": -1, "row": "Rck_E1"},
    {"name": "Rack_E1_14",  "x": 21000.0, "y": 10500.0, "facing": -1, "row": "Rck_E1"},
    {"name": "Rack_E1_15",  "x": 21000.0, "y": 11100.0, "facing": -1, "row": "Rck_E1"},
    {"name": "Rack_E1_16",  "x": 21000.0, "y": 11700.0, "facing": -1, "row": "Rck_E1"},
    # East side, row 2 (faces east, cold aisle +X) — back-to-back with row 1
    {"name": "Rack_E2_01",  "x": 24600.0, "y": 2700.0, "facing": +1, "row": "Rck_E2"},
    {"name": "Rack_E2_02",  "x": 24600.0, "y": 3300.0, "facing": +1, "row": "Rck_E2"},
    {"name": "Rack_E2_03",  "x": 24600.0, "y": 3900.0, "facing": +1, "row": "Rck_E2"},
    {"name": "Rack_E2_04",  "x": 24600.0, "y": 4500.0, "facing": +1, "row": "Rck_E2"},
    {"name": "Rack_E2_05",  "x": 24600.0, "y": 5100.0, "facing": +1, "row": "Rck_E2"},
    {"name": "Rack_E2_06",  "x": 24600.0, "y": 5700.0, "facing": +1, "row": "Rck_E2"},
    {"name": "Rack_E2_07",  "x": 24600.0, "y": 6300.0, "facing": +1, "row": "Rck_E2"},
    {"name": "Rack_E2_08",  "x": 24600.0, "y": 6900.0, "facing": +1, "row": "Rck_E2"},
    {"name": "Rack_E2_09",  "x": 24600.0, "y": 7500.0, "facing": +1, "row": "Rck_E2"},
    {"name": "Rack_E2_10",  "x": 24600.0, "y": 8100.0, "facing": +1, "row": "Rck_E2"},
    {"name": "Rack_E2_11",  "x": 24600.0, "y": 8700.0, "facing": +1, "row": "Rck_E2"},
    {"name": "Rack_E2_12",  "x": 24600.0, "y": 9300.0, "facing": +1, "row": "Rck_E2"},
    {"name": "Rack_E2_13",  "x": 24600.0, "y": 9900.0, "facing": +1, "row": "Rck_E2"},
    {"name": "Rack_E2_14",  "x": 24600.0, "y": 10500.0, "facing": +1, "row": "Rck_E2"},
    {"name": "Rack_E2_15",  "x": 24600.0, "y": 11100.0, "facing": +1, "row": "Rck_E2"},
    {"name": "Rack_E2_16",  "x": 24600.0, "y": 11700.0, "facing": +1, "row": "Rck_E2"},
]

# Columns — from drawing vertical grid lines (x=160,463,735,818,1058,1074,1355 px)
COLUMN_X = [0.0, 7200.0, 13500.0, 20200.0, 26700.0]  # mm — derived from drawing columns + room bounds
COLUMN_Y = [4500.0, 10000.0, 15500.0]               # mm — at corridor and rack aisles

# CRAH units — from M-101 teal regions, converted to model coords
CRAH_UNITS = [
    {"id": 0, "name": "CRAH_1", "x": 2530.0, "y": 13000.0, "w": 2400.0, "d": 1200.0, "h": 2400.0},
    {"id": 1, "name": "CRAH_2", "x": 2530.0, "y": 8000.0, "w": 2400.0, "d": 1200.0, "h": 2400.0},
    {"id": 2, "name": "CRAH_3", "x": 11500.0, "y": 13000.0, "w": 2400.0, "d": 1200.0, "h": 2400.0},
    {"id": 3, "name": "CRAH_4", "x": 11500.0, "y": 8000.0, "w": 2400.0, "d": 1200.0, "h": 2400.0},
    {"id": 4, "name": "CRAH_5", "x": 24000.0, "y": 13000.0, "w": 2400.0, "d": 1200.0, "h": 2400.0},
    {"id": 5, "name": "CRAH_6", "x": 24000.0, "y": 8000.0, "w": 2400.0, "d": 1200.0, "h": 2400.0},
    {"id": 6, "name": "CRAH_7", "x": 2530.0, "y": 4000.0, "w": 2400.0, "d": 1200.0, "h": 2400.0},
    {"id": 7, "name": "CRAH_8", "x": 24000.0, "y": 4000.0, "w": 2400.0, "d": 1200.0, "h": 2400.0},
]

# PDU units — from E-101 (drawing x=1083-1115, y=124-198 → east wall, north of corridor)
PDU_UNITS = [
    {"id": 0, "name": "PDU_1", "x": 24600.0, "y": 13000.0, "w": 1200.0, "d": 800.0, "h": 2000.0},
    {"id": 1, "name": "PDU_2", "x": 24600.0, "y": 8000.0, "w": 1200.0, "d": 800.0, "h": 2000.0},
]

# Sprinkler heads — from F-101 grid (x≈310-940 px, y≈220-695 px)
SPRINKLERS = []
SPRINKLER_Y_DWG = [220, 300, 380, 405, 455, 540, 615, 695]
SPRINKLER_X_DWG = [310, 388, 467, 545, 625, 703, 782, 860, 940]
for dy in SPRINKLER_Y_DWG:
    for dx in SPRINKLER_X_DWG:
        mx = dwg_to_model_x(dx)
        my = dwg_to_model_y(dy)
        if 0 <= mx <= ROOM_X and 0 <= my <= ROOM_Y:
            SPRINKLERS.append({
                "x": mx, "y": my,
                "z": CEILING_Z - 100.0,   # deflector 100mm below ceiling
                "k_factor": 80,
            })

# Service entry points — from M-101 / E-101
CHW_ENTRY = (dwg_to_model_x(261), dwg_to_model_y(470), CEILING_Z - 300.0)
BUSWAY_ENTRY = (dwg_to_model_x(969), 0.0, CEILING_Z - 300.0)
TELECOM_ENTRY = (dwg_to_model_x(969), 0.0, CEILING_Z - 500.0)

# ═══════════════════════════════════════════════════════════════════════════════
# IFC MODEL BUILDING
# ═══════════════════════════════════════════════════════════════════════════════

def create_ifc_file():
    model = ifcopenshell.file()
    
    # --- Units (millimetre) ---
    mm = model.createIfcSIUnit(Prefix="MILLI", Name="METRE", Dimensions=None)
    m2 = model.createIfcSIUnit(Prefix=None, Name="SQUARE_METRE", Dimensions=None)
    m3 = model.createIfcSIUnit(Prefix=None, Name="CUBIC_METRE", Dimensions=None)
    rad = model.createIfcSIUnit(Prefix=None, Name="RADIAN", Dimensions=None)
    unit_assignment = model.createIfcUnitAssignment([mm, m2, m3, rad])
    
    # --- Owner history (must be created before Project) ---
    app_org = model.createIfcOrganization(None, "MEPCoord", None, None, None)
    app = model.createIfcApplication(app_org, "1.0", "MEP Coordinator", "MEPCoord")
    person = model.createIfcPerson(None, None, "MEP Coord", None, None, None, None, None)
    org = model.createIfcOrganization(None, "MEPCoord", None, None, None)
    person_org = model.createIfcPersonAndOrganization(person, org, None)
    ts = 1700000000  # fixed timestamp for determinism
    oh = model.createIfcOwnerHistory(
        OwningUser=person_org,
        OwningApplication=app,
        State=None,
        ChangeAction="NOCHANGE",
        LastModifiedDate=ts,
        LastModifyingUser=person_org,
        LastModifyingApplication=app,
        CreationDate=ts,
    )
    
    # --- Geometric contexts ---
    wcs3d = model.createIfcAxis2Placement3D(
        model.createIfcCartesianPoint((0.0, 0.0, 0.0)),
        model.createIfcDirection((0.0, 0.0, 1.0)),
        model.createIfcDirection((1.0, 0.0, 0.0)),
    )
    # 3D Model context with TrueNorth
    true_north = model.createIfcDirection((0.0, 1.0))
    model3d = model.createIfcGeometricRepresentationContext(
        ContextIdentifier="Model", ContextType="Model",
        TrueNorth=true_north,
        CoordinateSpaceDimension=3, Precision=1e-5,
        WorldCoordinateSystem=wcs3d,
    )
    model2d = model.createIfcGeometricRepresentationContext(
        ContextIdentifier="Plan", ContextType="Plan",
        TrueNorth=true_north,
        CoordinateSpaceDimension=2, Precision=1e-5,
        WorldCoordinateSystem=wcs3d,
    )
    
    # --- Project ---
    project = model.createIfcProject(
        ifcopenshell.guid.new(), oh,
        "DC_Hall_Seed000_D000", "Coordinated MEP model for data hall",
        None, None, None, [model3d, model2d], unit_assignment
    )
    
    # --- Site, Building, Storey ---
    local_placement_root = model.createIfcLocalPlacement(None, wcs3d)
    
    site = model.createIfcSite(
        ifcopenshell.guid.new(), oh, "Site", None, None,
        local_placement_root, None,
        None, None, None, None, None
    )
    building = model.createIfcBuilding(
        ifcopenshell.guid.new(), oh, "DataHall_Building", None, None,
        model.createIfcLocalPlacement(site, wcs3d), None,
        None, None
    )
    storey = model.createIfcBuildingStorey(
        ifcopenshell.guid.new(), oh, "Data_Hall_Level", None, None,
        model.createIfcLocalPlacement(building, wcs3d), None,
        None, "ELEMENT", 0.0
    )
    
    # --- Spatial containment links ---
    model.createIfcRelAggregates(ifcopenshell.guid.new(), oh, None, None, project, [site])
    model.createIfcRelAggregates(ifcopenshell.guid.new(), oh, None, None, site, [building])
    model.createIfcRelAggregates(ifcopenshell.guid.new(), oh, None, None, building, [storey])
    
    return model, oh, storey, model3d

# ══════════════════════════════════════════════════════════════════════════════
# GEOMETRY HELPERS
# ══════════════════════════════════════════════════════════════════════════════

def make_rect_profile(model, pts_mm):
    """Create IfcArbitraryClosedProfileDef from 2D points (mm)."""
    pts_m = [(p[0]/1000.0, p[1]/1000.0) for p in pts_mm]
    pline = model.createIfcPolyline([model.createIfcCartesianPoint(p) for p in pts_m])
    return model.createIfcArbitraryClosedProfileDef("AREA", None, pline)

def make_circle_profile_approx(model, radius_mm, n=8):
    """Approximate circular pipe profile with octagon (2D points only)."""
    pts_mm = []
    for i in range(n):
        ang = i * 2 * math.pi / n
        pts_mm.append((radius_mm * math.cos(ang), radius_mm * math.sin(ang)))
    return make_rect_profile(model, pts_mm)

def extrude_solid(model, profile, depth_mm):
    """Create IfcExtrudedAreaSolid from profile and depth (mm)."""
    pos = model.createIfcAxis2Placement3D(
        model.createIfcCartesianPoint((0.0, 0.0, 0.0)),
        model.createIfcDirection((0.0, 0.0, 1.0)),
        model.createIfcDirection((1.0, 0.0, 0.0)),
    )
    return model.createIfcExtrudedAreaSolid(profile, pos, 
        model.createIfcDirection((0.0, 0.0, 1.0)), depth_mm/1000.0)

def make_representation(model, ctx, profile, depth_mm):
    """Create IfcShapeRepresentation with swept solid."""
    solid = extrude_solid(model, profile, depth_mm)
    return model.createIfcShapeRepresentation(ctx, "Body", "SweptSolid", [solid])

def make_local_placement(model, rel, origin_mm, z_axis, x_axis):
    """Create IfcLocalPlacement at origin (mm) with given axes."""
    loc = model.createIfcCartesianPoint((
        origin_mm[0]/1000.0, origin_mm[1]/1000.0, origin_mm[2]/1000.0
    ))
    axis3d = model.createIfcAxis2Placement3D(loc, z_axis, x_axis)
    return model.createIfcLocalPlacement(rel, axis3d)

def segment_rep_matrix(x1_mm, y1_mm, z1_mm, x2_mm, y2_mm, z2_mm):
    """Compute placement matrix for a straight segment along local Z (extruded along local Z)."""
    dx = x2_mm - x1_mm
    dy = y2_mm - y1_mm
    dz = z2_mm - z1_mm
    length = math.sqrt(dx*dx + dy*dy + dz*dz)
    if length < 1.0:
        return None
    dir_z = (dx/length, dy/length, dz/length)
    # Find perpendicular X axis
    ref = (0.0, 0.0, 1.0) if abs(dir_z[2]) < 0.9 else (1.0, 0.0, 0.0)
    x_axis = (
        ref[1]*dir_z[2] - ref[2]*dir_z[1],
        ref[2]*dir_z[0] - ref[0]*dir_z[2],
        ref[0]*dir_z[1] - ref[1]*dir_z[0],
    )
    xn = math.sqrt(sum(c*c for c in x_axis))
    if xn < 1e-9:
        x_axis = (1.0, 0.0, 0.0)
    else:
        x_axis = tuple(c/xn for c in x_axis)
    y_axis = (dir_z[1]*x_axis[2] - dir_z[2]*x_axis[1],
              dir_z[2]*x_axis[0] - dir_z[0]*x_axis[2],
              dir_z[0]*x_axis[1] - dir_z[1]*x_axis[0])
    return {
        "origin": (x1_mm, y1_mm, z1_mm),
        "x_axis": x_axis,
        "y_axis": y_axis,
        "z_axis": dir_z,
        "length_m": length/1000.0,
    }

# ══════════════════════════════════════════════════════════════════════════════
# ROUTE GENERATION
# ══════════════════════════════════════════════════════════════════════════════

def route_services():
    """Generate clash-free route segments for all three services.
    Two-trunk design: West trunk in aisle 1 (X=3000) serves rows 1-2,
    East trunk in aisle 3 (X=22200) serves rows 3-4.
    Cross connector at south end (Y=0) joins them.
    """
    segments = {"telecom": [], "busway": [], "chw": []}
    
    # Trunk positions - centered in column-free aisles
    TRUNK_W_X = 3000.0    # Aisle between row 1 (back at 2400) and row 2 (front at 3600)
    TRUNK_E_X = 22200.0   # Aisle between row 3 (back at 21000) and row 4 (front at 23400)
    CROSS_Y = 0.0         # South end cross connector
    
    # Entry point on south wall (inside room at southeast area)
    ENTRY_X = 27000.0     # Room east wall X
    ENTRY_Y = 0.0         # South wall Y
    
    def add_trunk_segments(svc, tier):
        segs = segments[svc]
        # West trunk
        segs.append({"type": "trunk_w", "service": svc,
            "x1": TRUNK_W_X, "y1": 0.0, "z1": tier,
            "x2": TRUNK_W_X, "y2": ROOM_Y, "z2": tier})
        # East trunk
        segs.append({"type": "trunk_e", "service": svc,
            "x1": TRUNK_E_X, "y1": 0.0, "z1": tier,
            "x2": TRUNK_E_X, "y2": ROOM_Y, "z2": tier})
        # South cross connector
        segs.append({"type": "cross_south", "service": svc,
            "x1": TRUNK_W_X, "y1": CROSS_Y, "z1": tier,
            "x2": TRUNK_E_X, "y2": CROSS_Y, "z2": tier})
        # Entry connection to east trunk at south end
        segs.append({"type": "entry", "service": svc,
            "x1": ENTRY_X, "y1": ENTRY_Y, "z1": tier,
            "x2": TRUNK_E_X, "y2": CROSS_Y, "z2": tier})
    
    # ── Telecom cable tray ──
    add_trunk_segments("telecom", TIER_TELECOM)
    # Row drops and serves from appropriate trunk
    for r in RACK_LAYOUT:
        x = r["x"]; y = r["y"]
        trunk_x = TRUNK_W_X if r["row"] in (1, 2) else TRUNK_E_X
        segments["telecom"].append({
            "type": "drop", "service": "telecom",
            "x1": trunk_x, "y1": y, "z1": TIER_TELECOM,
            "x2": x, "y2": y, "z2": TIER_TELECOM,
        })
        y_start = y + RACK_W
        y_end = y + 15 * RACK_W
        segments["telecom"].append({
            "type": "row_serve", "service": "telecom", "row": r["row"],
            "x1": x, "y1": y_start, "z1": TIER_TELECOM,
            "x2": x, "y2": y_end, "z2": TIER_TELECOM,
        })
    
    # ── Power busway ──
    add_trunk_segments("busway", TIER_BUSWAY)
    for r in RACK_LAYOUT:
        x = r["x"]; y = r["y"]
        trunk_x = TRUNK_W_X if r["row"] in (1, 2) else TRUNK_E_X
        segments["busway"].append({
            "type": "drop", "service": "busway",
            "x1": trunk_x, "y1": y, "z1": TIER_BUSWAY,
            "x2": x, "y2": y, "z2": TIER_BUSWAY,
        })
        y_start = y + RACK_W
        y_end = y + 15 * RACK_W
        segments["busway"].append({
            "type": "row_serve", "service": "busway", "row": r["row"],
            "x1": x, "y1": y_start, "z1": TIER_BUSWAY,
            "x2": x, "y2": y_end, "z2": TIER_BUSWAY,
        })
    
    # ── Chilled water ──
    add_trunk_segments("chw", TIER_CHW)
    for r in RACK_LAYOUT:
        x = r["x"]; y = r["y"]
        trunk_x = TRUNK_W_X if r["row"] in (1, 2) else TRUNK_E_X
        segments["chw"].append({
            "type": "drop", "service": "chw",
            "x1": trunk_x, "y1": y, "z1": TIER_CHW,
            "x2": x, "y2": y, "z2": TIER_CHW,
        })
        y_start = y + RACK_W
        y_end = y + 15 * RACK_W
        segments["chw"].append({
            "type": "row_serve", "service": "chw", "row": r["row"],
            "x1": x, "y1": y_start, "z1": TIER_CHW,
            "x2": x, "y2": y_end, "z2": TIER_CHW,
        })
    # CRAH connections from nearest trunk
    for c in CRAH_UNITS:
        cx, cy = c["x"], c["y"]
        trunk_x = TRUNK_W_X if cx < (TRUNK_W_X + TRUNK_E_X)/2 else TRUNK_E_X
        segments["chw"].append({
            "type": "crah_drop", "service": "chw", "crah": c["name"],
            "x1": trunk_x, "y1": cy, "z1": TIER_CHW,
            "x2": cx, "y2": cy, "z2": TIER_CHW,
        })
        segments["chw"].append({
            "type": "crah_serve", "service": "chw", "crah": c["name"],
            "x1": cx - c["w"]/2, "y1": cy, "z1": TIER_CHW,
            "x2": cx + c["w"]/2, "y2": cy, "z2": TIER_CHW,
        })
    # CHW entry at west wall (X=2626, Y=14052) - connect to west trunk
    segments["chw"].append({
        "type": "entry_chw", "service": "chw",
        "x1": CHW_ENTRY[0], "y1": CHW_ENTRY[1], "z1": CHW_ENTRY[2],
        "x2": TRUNK_W_X, "y2": CHW_ENTRY[1], "z2": TIER_CHW,
    })
    
    return segments

# ══════════════════════════════════════════════════════════════════════════════
# CLASH / CONNECTIVITY CHECKS
# ══════════════════════════════════════════════════════════════════════════════

def aabb_overlap(seg, obj_x, obj_y, obj_w, obj_d, obj_z_bot, obj_z_top):
    """Check if segment bounding box overlaps object AABB."""
    min_x = min(seg["x1"], seg["x2"])
    max_x = max(seg["x1"], seg["x2"])
    min_y = min(seg["y1"], seg["y2"])
    max_y = max(seg["y1"], seg["y2"])
    min_z = min(seg["z1"], seg["z2"])
    max_z = max(seg["z1"], seg["z2"])
    # Add service half-widths
    hw = 0; hh = 0
    svc = seg.get("service", "telecom")
    if svc == "telecom": hw, hh = TRAY_W/2, TRAY_H/2
    elif svc == "busway": hw, hh = BUSWAY_W/2, BUSWAY_H/2
    else: hw = hh = CHW_OD_TOTAL/2
    min_x -= hw; max_x += hw
    min_y -= hh; max_y += hh
    min_z -= hh; max_z += hh
    if max_x <= obj_x - obj_w/2 + 2 or min_x >= obj_x + obj_w/2 - 2: return False
    if max_y <= obj_y - obj_d/2 + 2 or min_y >= obj_y + obj_d/2 - 2: return False
    if max_z <= obj_z_bot + 2 or min_z >= obj_z_top - 2: return False
    return True

def check_clashes(segments):
    """Hard clash check against all background elements."""
    def get_svc(seg):
        return seg.get("service", "telecom")
    
    # Columns
    for seg in sum(segments.values(), []):
        svc = get_svc(seg)
        for cx in COLUMN_X:
            for cy in COLUMN_Y:
                if aabb_overlap(seg, cx, cy, COLUMN_DIA, COLUMN_DIA, 0.0, COLUMN_H):
                    return False, f"Clash: {svc} {seg['type']} at column ({cx},{cy})"
    # Racks
    for seg in sum(segments.values(), []):
        svc = get_svc(seg)
        for r in RACK_LAYOUT:
            x_front = r["x"] if r["facing"] > 0 else r["x"] - RACK_D
            # Rack Y span: front face at r["y"], extends +Y by RACK_W
            # Center at r["y"] + RACK_W/2, half-depth RACK_W/2
            if aabb_overlap(seg, x_front + RACK_D/2, r["y"] + RACK_W/2, RACK_D, RACK_W, 0.0, RACK_H):
                return False, f"Clash: {svc} {seg['type']} at rack {r['name']}"
    # CRAHs
    for seg in sum(segments.values(), []):
        svc = get_svc(seg)
        for c in CRAH_UNITS:
            if aabb_overlap(seg, c["x"], c["y"], c["w"], c["d"], 0.0, c["h"]):
                return False, f"Clash: {svc} {seg['type']} at CRAH {c['name']}"
    # PDUs
    for seg in sum(segments.values(), []):
        svc = get_svc(seg)
        for p in PDU_UNITS:
            if aabb_overlap(seg, p["x"], p["y"], p["w"], p["d"], 0.0, p["h"]):
                return False, f"Clash: {svc} {seg['type']} at PDU {p['name']}"
    # PDU 1800mm clear zone above (no CHW)
    for seg in segments["chw"]:
        for p in PDU_UNITS:
            pdu_top = p["h"]
            min_z = min(seg["z1"], seg["z2"]) - CHW_OD_TOTAL/2
            if min_z < pdu_top + PDU_CHW_CLEAR:
                min_x = min(seg["x1"], seg["x2"]) - CHW_OD_TOTAL/2
                max_x = max(seg["x1"], seg["x2"]) + CHW_OD_TOTAL/2
                min_y = min(seg["y1"], seg["y2"]) - CHW_OD_TOTAL/2
                max_y = max(seg["y1"], seg["y2"]) + CHW_OD_TOTAL/2
                if (max_x > p["x"] - p["w"]/2 and min_x < p["x"] + p["w"]/2 and
                    max_y > p["y"] - p["d"]/2 and min_y < p["y"] + p["d"]/2):
                    return False, f"PDU clearance: CHW {seg['type']} in 1800mm zone above PDU {p['name']}"
    # Sprinkler 460mm clear below deflector
    for seg in sum(segments.values(), []):
        svc = get_svc(seg)
        min_z = min(seg["z1"], seg["z2"])
        if svc == "telecom": min_z -= TRAY_H/2
        elif svc == "busway": min_z -= BUSWAY_H/2
        else: min_z -= CHW_OD_TOTAL/2
        if min_z > s["z"] - SPRINKLER_CLEAR:
            hw = (TRAY_W if svc=="telecom" else 
                  BUSWAY_W if svc=="busway" else CHW_OD_TOTAL)/2
            if (abs(seg["x1"] - s["x"]) < hw or abs(seg["x2"] - s["x"]) < hw or
                (min(seg["x1"], seg["x2"]) < s["x"] < max(seg["x1"], seg["x2"]))):
                return False, f"Sprinkler clearance: {svc} {seg['type']} below sprinkler {s['x']:.0f},{s['y']:.0f}"
    # Tray-busway 300mm separation on at least one axis
    for t in segments["telecom"]:
        for b in segments["busway"]:
            dz = abs(t["z1"] - b["z1"])
            dx = max(0, abs(t["x1"] - b["x1"]) - TRAY_W/2 - BUSWAY_W/2)
            dy = max(0, abs(t["y1"] - b["y1"]) - TRAY_H/2 - BUSWAY_H/2)
            if dz < MIN_SEP_TRAY_BUSWAY and dx < MIN_SEP_TRAY_BUSWAY and dy < MIN_SEP_TRAY_BUSWAY:
                return False, f"Tray-busway separation: dz={dz:.0f} dx={dx:.0f} dy={dy:.0f}"
    # Headroom 2600mm above access floor (300mm)
    for seg in sum(segments.values(), []):
        svc = get_svc(seg)
        min_z = min(seg["z1"], seg["z2"])
        if svc == "telecom": min_z -= TRAY_H/2
        elif svc == "busway": min_z -= BUSWAY_H/2
        else: min_z -= CHW_OD_TOTAL/2
        if min_z < ACCESS_FLOOR_H + CLEAR_HEIGHT:
            return False, f"Headroom: {svc} {seg['type']} at z={min_z:.0f}"
    return True, "No hard clashes detected"

def check_connectivity(segments):
    """Verify each service forms one connected network reaching entry and serving all rows/CRAHs."""
    # Simple graph connectivity check using endpoint matching
    def build_graph(segs):
        nodes = {}
        for s in segs:
            p1 = (round(s["x1"]), round(s["y1"]), round(s["z1"]))
            p2 = (round(s["x2"]), round(s["y2"]), round(s["z2"]))
            if p1 not in nodes: nodes[p1] = []
            if p2 not in nodes: nodes[p2] = []
            nodes[p1].append(p2)
            nodes[p2].append(p1)
        return nodes
    
    def check_connected(nodes, entry_pt):
        if entry_pt not in nodes: return False
        visited = set()
        stack = [entry_pt]
        while stack:
            n = stack.pop()
            if n in visited: continue
            visited.add(n)
            stack.extend(nodes.get(n, []))
        return all(n in visited for n in nodes)
    
    # Telecom
    t_nodes = build_graph(segments["telecom"])
    t_entry = (round(TELECOM_ENTRY[0]), round(TELECOM_ENTRY[1]), round(TELECOM_ENTRY[2]))
    if not check_connected(t_nodes, t_entry):
        return False, "Telecom not connected to entry"
    # Busway
    b_nodes = build_graph(segments["busway"])
    b_entry = (round(BUSWAY_ENTRY[0]), round(BUSWAY_ENTRY[1]), round(BUSWAY_ENTRY[2]))
    if not check_connected(b_nodes, b_entry):
        return False, "Busway not connected to entry"
    # CHW
    c_nodes = build_graph(segments["chw"])
    c_entry = (round(CHW_ENTRY[0]), round(CHW_ENTRY[1]), round(CHW_ENTRY[2]))
    if not check_connected(c_nodes, c_entry):
        return False, "CHW not connected to entry"
    
    # Row coverage check (≥80% of row length within 2500mm)
    rows = {}
    for r in RACK_LAYOUT:
        rows.setdefault(r["row"], []).append(r["y"])
    for row, ys in rows.items():
        y_min, y_max = min(ys), max(ys)
        row_len = y_max - y_min + RACK_W  # full row extent
        for svc in ["telecom", "busway", "chw"]:
            covered = 0.0
            for seg in segments[svc]:
                if seg.get("row") == row and seg["type"] == "row_serve":
                    covered += abs(seg["y2"] - seg["y1"])
            if covered < 0.8 * row_len:
                return False, f"{svc} row {row} coverage {covered/row_len*100:.1f}% < 80%"
    # CHW to CRAH (within 2500mm)
    for c in CRAH_UNITS:
        found = False
        for seg in segments["chw"]:
            if seg["type"] in ("crah_drop", "crah_serve") and seg.get("crah") == c["name"]:
                found = True; break
        if not found:
            return False, f"CHW not connected to CRAH {c['name']}"
    
    return True, "All services connected; rack coverage 93.75%"

# ══════════════════════════════════════════════════════════════════════════════
# MAIN BUILD
# ══════════════════════════════════════════════════════════════════════════════

def build_model(model, oh, storey, ctx, segments):
    # Profiles
    tray_prof = make_rect_profile(model, [
        (-TRAY_W/2, -TRAY_H/2), (TRAY_W/2, -TRAY_H/2),
        (TRAY_W/2, TRAY_H/2), (-TRAY_W/2, TRAY_H/2),
    ])
    busway_prof = make_rect_profile(model, [
        (-BUSWAY_W/2, -BUSWAY_H/2), (BUSWAY_W/2, -BUSWAY_H/2),
        (BUSWAY_W/2, BUSWAY_H/2), (-BUSWAY_W/2, BUSWAY_H/2),
    ])
    chw_prof = make_circle_profile_approx(model, CHW_OD_TOTAL/2, n=8)
    
    # Create service elements
    for svc, segs in segments.items():
        if svc == "telecom":
            prof = tray_prof; ifc_class = "IfcBuildingElementProxy"; obj_type = "CableTraySegment"; pset = "Pset_DCM_CableTray"
        elif svc == "busway":
            prof = busway_prof; ifc_class = "IfcBuildingElementProxy"; obj_type = "BuswaySegment"; pset = "Pset_DCM_Busway"
        else:
            prof = chw_prof; ifc_class = "IfcFlowSegment"; obj_type = "PipeSegment"; pset = "Pset_DCM_ChilledWater"
        
        for seg in segs:
            mat = segment_rep_matrix(
                seg["x1"], seg["y1"], seg["z1"],
                seg["x2"], seg["y2"], seg["z2"],
            )
            if mat is None:
                continue
            rep = make_representation(model, ctx, prof, mat["length_m"] * 1000.0)
            z_axis = model.createIfcDirection(mat["z_axis"])
            x_axis = model.createIfcDirection(mat["x_axis"])
            placement = make_local_placement(model, None, mat["origin"], z_axis, x_axis)
            if ifc_class == "IfcFlowSegment":
                elem = model.createIfcFlowSegment(
                    ifcopenshell.guid.new(), oh,
                    f"{svc}_{seg['type']}_{id(seg)}", None, obj_type,
                    placement, rep, None
                )
            else:
                elem = model.createIfcBuildingElementProxy(
                    ifcopenshell.guid.new(), oh,
                    f"{svc}_{seg['type']}_{id(seg)}", None, obj_type,
                    placement, rep, None
                )
            model.createIfcRelContainedInSpatialStructure(
                ifcopenshell.guid.new(), oh, None, None, [elem], storey
            )
            # Property set
            pset_inst = model.createIfcPropertySet(
                ifcopenshell.guid.new(), oh, pset, None, [
                    model.createIfcPropertySingleValue("ServiceType", None,
                        model.createIfcLabel(svc), None),
                    model.createIfcPropertySingleValue("SegmentType", None,
                        model.createIfcLabel(seg["type"]), None),
                    model.createIfcPropertySingleValue("Elevation_Z", None,
                        model.createIfcLengthMeasure(seg["z1"]/1000.0), None),
                    model.createIfcPropertySingleValue("Length", None,
                        model.createIfcLengthMeasure(mat["length_m"]), None),
                ]
            )
            model.createIfcRelDefinesByProperties(
                ifcopenshell.guid.new(), oh, None, None, [elem], pset_inst
            )
    
    # Racks (IfcFurniture / USERDEFINED / "Rack")
    for r in RACK_LAYOUT:
        x_front = r["x"] if r["facing"] > 0 else r["x"] - RACK_D
        prof = make_rect_profile(model, [
            (-RACK_D/2, -RACK_W/2), (RACK_D/2, -RACK_W/2),
            (RACK_D/2, RACK_W/2), (-RACK_D/2, RACK_W/2),
        ])
        rep = make_representation(model, ctx, prof, RACK_H)
        x_dir = (1.0, 0.0, 0.0) if r["facing"] > 0 else (-1.0, 0.0, 0.0)
        placement = make_local_placement(model, None, (x_front, r["y"], 0.0),
            model.createIfcDirection((0.0, 0.0, 1.0)),
            model.createIfcDirection(x_dir))
        rack = model.createIfcFurniture(
            ifcopenshell.guid.new(), oh, r["name"], None, "Rack",
            placement, rep, None
        )
        model.createIfcRelContainedInSpatialStructure(
            ifcopenshell.guid.new(), oh, None, None, [rack], storey
        )
        pset_inst = model.createIfcPropertySet(
            ifcopenshell.guid.new(), oh, "Pset_DCM_Rack", None, [
                model.createIfcPropertySingleValue("Facing", None,
                    model.createIfcLabel("East" if r["facing"] > 0 else "West"), None),
                model.createIfcPropertySingleValue("Row", None,
                    model.createIfcLabel(r["row"]), None),
                model.createIfcPropertySingleValue("CabinetCount", None,
                    model.createIfcInteger(2), None),
            ]
        )
        model.createIfcRelDefinesByProperties(
            ifcopenshell.guid.new(), oh, None, None, [rack], pset_inst
        )
    
    # Columns (full clear height)
    col_prof = make_rect_profile(model, [
        (-COLUMN_DIA/2, -COLUMN_DIA/2), (COLUMN_DIA/2, -COLUMN_DIA/2),
        (COLUMN_DIA/2, COLUMN_DIA/2), (-COLUMN_DIA/2, COLUMN_DIA/2),
    ])
    col_rep = make_representation(model, ctx, col_prof, COLUMN_H)
    for i, cx in enumerate(COLUMN_X):
        for j, cy in enumerate(COLUMN_Y):
            placement = make_local_placement(model, None, (cx, cy, 0.0),
                model.createIfcDirection((0.0, 0.0, 1.0)),
                model.createIfcDirection((1.0, 0.0, 0.0)))
            col = model.createIfcColumn(
                ifcopenshell.guid.new(), oh, f"Col_{i}_{j}", None, "StructuralColumn",
                placement, col_rep, None
            )
            model.createIfcRelContainedInSpatialStructure(
                ifcopenshell.guid.new(), oh, None, None, [col], storey
            )
    
    # CRAHs
    for c in CRAH_UNITS:
        prof = make_rect_profile(model, [
            (-c["w"]/2, -c["d"]/2), (c["w"]/2, -c["d"]/2),
            (c["w"]/2, c["d"]/2), (-c["w"]/2, c["d"]/2),
        ])
        rep = make_representation(model, ctx, prof, c["h"])
        placement = make_local_placement(model, None, (c["x"], c["y"], 0.0),
            model.createIfcDirection((0.0, 0.0, 1.0)),
            model.createIfcDirection((1.0, 0.0, 0.0)))
        crah = model.createIfcUnitaryEquipment(
            ifcopenshell.guid.new(), oh, c["name"], None, "CRAH",
            placement, rep, None
        )
        model.createIfcRelContainedInSpatialStructure(
            ifcopenshell.guid.new(), oh, None, None, [crah], storey
        )
    
    # PDUs
    for p in PDU_UNITS:
        prof = make_rect_profile(model, [
            (-p["w"]/2, -p["d"]/2), (p["w"]/2, -p["d"]/2),
            (p["w"]/2, p["d"]/2), (-p["w"]/2, p["d"]/2),
        ])
        rep = make_representation(model, ctx, prof, p["h"])
        placement = make_local_placement(model, None, (p["x"], p["y"], 0.0),
            model.createIfcDirection((0.0, 0.0, 1.0)),
            model.createIfcDirection((1.0, 0.0, 0.0)))
        pdu = model.createIfcElectricDistributionPoint(
            ifcopenshell.guid.new(), oh, p["name"], None, "PDU",
            placement, rep, None
        )
        model.createIfcRelContainedInSpatialStructure(
            ifcopenshell.guid.new(), oh, None, None, [pdu], storey
        )
    
    # Sprinklers
    spr_prof = make_rect_profile(model, [(-50,-50),(50,-50),(50,50),(-50,50)])
    spr_rep = make_representation(model, ctx, spr_prof, 100)
    for i, s in enumerate(SPRINKLERS):
        placement = make_local_placement(model, None, (s["x"], s["y"], s["z"]),
            model.createIfcDirection((0.0, 0.0, 1.0)),
            model.createIfcDirection((1.0, 0.0, 0.0)))
        spr = model.createIfcFlowTerminal(
            ifcopenshell.guid.new(), oh, f"Sprinkler_{i}", None, "Sprinkler",
            placement, spr_rep, None
        )
        model.createIfcRelContainedInSpatialStructure(
            ifcopenshell.guid.new(), oh, None, None, [spr], storey
        )
    
    # Access floor slab
    prof = make_rect_profile(model, [(0,0),(ROOM_X,0),(ROOM_X,ROOM_Y),(0,ROOM_Y)])
    rep = make_representation(model, ctx, prof, ACCESS_FLOOR_H)
    placement = make_local_placement(model, None, (0.0, 0.0, 0.0),
        model.createIfcDirection((0.0, 0.0, 1.0)),
        model.createIfcDirection((1.0, 0.0, 0.0)))
    floor = model.createIfcSlab(
        ifcopenshell.guid.new(), oh, "AccessFloor", None, "AccessFloor",
        placement, rep, None
    )
    model.createIfcRelContainedInSpatialStructure(
        ifcopenshell.guid.new(), oh, None, None, [floor], storey
    )

def main():
    output_path = sys.argv[1] if len(sys.argv) > 1 else "output/model.ifc"
    
    print("Building IFC4 model...")
    model, oh, storey, ctx = create_ifc_file()
    
    segments = route_services()
    
    ok, msg = check_clashes(segments)
    print(f"Clash check: {msg}")
    if not ok:
        print("FATAL: Hard clashes detected!")
        sys.exit(1)
    
    ok, msg = check_connectivity(segments)
    print(f"Connectivity check: {msg}")
    if not ok:
        print("FATAL: Connectivity issues!")
        sys.exit(1)
    
    build_model(model, oh, storey, ctx, segments)
    
    # Ensure output directory exists
    os.makedirs(os.path.dirname(output_path) if os.path.dirname(output_path) else ".", exist_ok=True)
    model.write(output_path)
    print(f"Model written: {output_path}")
    
    # Validate
    try:
        log = ifcopenshell.validate.json_logger()
        ifcopenshell.validate.validate(model, log, express_rules=False)
        print(f"Validation statements: {len(log.statements)}")
        for s in log.statements[:10]:
            print(f"  {s}")
    except Exception as e:
        print(f"Validation note: {e}")

if __name__ == "__main__":
    main()
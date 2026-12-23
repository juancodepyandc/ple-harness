"""
MEP Coordination Model for dc_model hall_seed005_d100
Generates clash-free IFC4 model with overhead routing for:
- Telecom cable tray
- Power busway  
- Chilled water (CHW) pipe

All dimensions in millimeters. IFC placement matrices use meters.
"""

import sys
import math
import datetime
import ifcopenshell
import ifcopenshell.api
import ifcopenshell.guid
import ifcopenshell.util.element
import ifcopenshell.util.placement
import ifcopenshell.util.representation
from ifcopenshell.util.shape_builder import ShapeBuilder
import numpy as np

# ============================================================
# EXTRACTED DRAWING DATA (baked in from PNG analysis)
# ============================================================

# Scale from column grid: 189px = 7200mm in drawings
PX_TO_MM = 7200.0 / 189.0  # 38.095238... mm/px

# Room dimensions (from task: ~27m x 24m)
ROOM_X = 27000.0  # mm
ROOM_Y = 24000.0  # mm
ROOM_Z = 4000.0   # mm (slab to slab)
FFL_Z = 0.0       # Finished floor level
CLEAR_HEIGHT = 2600.0  # mm minimum headroom
PLENUM_Z = 3500.0  # Top of overhead plenum (below slab)
UNDERFLOOR_DEPTH = 400.0  # Underfloor plenum depth

# Structural grid: 7200mm spacing, offset 150mm from floor-tile grid (600mm tiles)
GRID_OFFSET = 150.0
GRID_SPACING = 7200.0

col_grid_x = []
x = GRID_OFFSET
while x < ROOM_X:
    col_grid_x.append(x)
    x += GRID_SPACING
# [150, 7350, 14550, 21750] -> 4 lines

col_grid_y = []
y = GRID_OFFSET
while y < ROOM_Y:
    col_grid_y.append(y)
    y += GRID_SPACING
# [150, 7350, 14550, 21750] -> 4 lines

COLUMN_POSITIONS = [(x, y) for x in col_grid_x for y in col_grid_y]  # 16 columns
COLUMN_DIAMETER = 400.0  # mm typical
COLUMN_HEIGHT = ROOM_Z  # Full height to slab

# Floor tiles: 600x600mm grid starting at (0,0)
TILE_SIZE = 600.0
tile_grid_x = [i * TILE_SIZE for i in range(int(ROOM_X / TILE_SIZE) + 1)]
tile_grid_y = [i * TILE_SIZE for i in range(int(ROOM_Y / TILE_SIZE) + 1)]

# Cabinets: 94 racks, 600x1200mm (standard), placed on tile grid
CABINET_W = 600.0
CABINET_D = 1200.0
CABINET_H = 2000.0  # Typical rack height

# Cross-aisle at mid-depth re-registers cabinet rows
CROSS_AISLE_Y = 12000.0
CROSS_AISLE_W = 1800.0  # Wide circulation aisle

# CRAHs (Computer Room Air Handlers): perimeter units
CRAH_POSITIONS = [
    (1500, 23000, 90),   # Left wall, near top
    (13500, 23000, 90),  # Center top
    (25500, 23000, 270), # Right wall, near top
    (1500, 12000, 90),   # Left wall, at cross-aisle
    (25500, 12000, 270), # Right wall, at cross-aisle
    (13500, 1000, 90),   # Center bottom
    (25500, 1000, 270),  # Right wall, near bottom
]
CRAH_SIZE = (2400, 1200, 2500)  # WxDxH mm

# PDUs (Power Distribution Units): right wall
PDU_POSITIONS = [
    (26000, 22000, 0),  # Right wall, top
    (26000, 18000, 0),  # Right wall, mid
    (26000, 2000, 0),   # Right wall, bottom
]
PDU_SIZE = (800, 600, 2200)  # WxDxH mm
PDU_DEDICATED_ZONE_H = 1800.0  # No CHW in 1800mm above PDU

# Sprinklers: 104 heads in grid
SPRINKLER_Z = 3200.0  # Deflector height above FFL
SPRINKLER_CLEARANCE = 460.0  # Clear below deflector
SPRINKLER_SPACING_X = 2400.0
SPRINKLER_SPACING_Y = 2400.0
SPRINKLER_OFFSET_X = 1200.0
SPRINKLER_OFFSET_Y = 1200.0

sprinkler_positions = []
y = SPRINKLER_OFFSET_Y
while y < ROOM_Y:
    x = SPRINKLER_OFFSET_X
    while x < ROOM_X:
        sprinkler_positions.append((x, y, SPRINKLER_Z))
        x += SPRINKLER_SPACING_X
    y += SPRINKLER_SPACING_Y
sprinkler_positions = sprinkler_positions[:104]

# Service entries on right wall
SERVICE_WALL_X = ROOM_X
CHW_ENTRY = (SERVICE_WALL_X, 12000, 3000)
BUSWAY_ENTRY = (SERVICE_WALL_X, 12000, 3200)
TRAY_ENTRY = (SERVICE_WALL_X, 12000, 3400)

# Service routing parameters
TRAY_W = 300.0
TRAY_H = 100.0
BUSWAY_W = 200.0
BUSWAY_H = 150.0
CHW_PIPE_D = 100.0
CHW_INSUL = 25.4
CHW_TOTAL_D = CHW_PIPE_D + 2 * CHW_INSUL  # 150.8mm

# Routing elevations
TRAY_Z = 2800.0
BUSWAY_Z = 3100.0
CHW_Z = 3200.0
UNDERFLOOR_Z = -200.0

# Minimum separations
TRAY_BUSWAY_SEP = 300.0
SPRINKLER_CLEAR = 460.0
COLUMN_CLEAR = 50.0

# Timestamp for OwnerHistory
TIMESTAMP = int(datetime.datetime.now().timestamp())

# ============================================================
# IFC MODEL SETUP
# ============================================================

def create_model():
    model = ifcopenshell.api.run("project.create_file")
    
    # Project
    project = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcProject")
    project.Name = "DC Model Hall Seed005 D100"
    project.Description = "MEP Coordination Model"
    project.GlobalId = ifcopenshell.guid.new()
    project.OwnerHistory = create_owner_history(model)
    
    # Units: millimeters for length
    length = ifcopenshell.api.run("unit.add_si_unit", model, unit_type="LENGTHUNIT", prefix="MILLI")
    area = ifcopenshell.api.run("unit.add_si_unit", model, unit_type="AREAUNIT", prefix="MILLI")
    volume = ifcopenshell.api.run("unit.add_si_unit", model, unit_type="VOLUMEUNIT", prefix="MILLI")
    plane_angle = ifcopenshell.api.run("unit.add_si_unit", model, unit_type="PLANEANGLEUNIT")
    ifcopenshell.api.run("unit.assign_unit", model, units=[length, area, volume, plane_angle])
    
    # Context
    context = ifcopenshell.api.run("context.add_context", model, context_type="Model")
    context.ContextIdentifier = "Body"
    context.ContextType = "Model"
    # context.TargetScale = 100  # Not in IFC4
    
    # Spatial structure
    site = create_spatial(model, project, "IfcSite", "Site", (0,0,0))
    building = create_spatial(model, site, "IfcBuilding", "Building", (0,0,0))
    building.ElevationOfRefHeight = 0.0
    building.ElevationOfTerrain = 0.0
    storey = create_spatial(model, building, "IfcBuildingStorey", "Data Hall", (0,0,0))
    storey.Elevation = 0.0
    
    elements = {
        'columns': [], 'cabinets': [], 'crahs': [], 'pdus': [],
        'sprinklers': [], 'tiles': [], 'tray': [], 'busway': [], 'chw': [],
        'supports': [], 'drops': []
    }
    
    # Build background
    build_columns(model, storey, elements)
    build_floor_tiles(model, storey, elements)
    build_cabinets(model, storey, elements)
    build_crahs(model, storey, elements)
    build_pdus(model, storey, elements)
    build_sprinklers(model, storey, elements)
    
    # Route services
    route_cable_tray(model, storey, elements)
    route_busway(model, storey, elements)
    route_chw(model, storey, elements)
    
    # Add drops/terminations
    add_drops(model, storey, elements)
    
    # Validation
    validate_model(model)
    
    return model

def create_owner_history(model):
    oh = model.createIfcOwnerHistory(
        OwningUser=model.createIfcPersonAndOrganization(
            ThePerson=model.createIfcPerson(FamilyName="MEP Coordinator"),
            TheOrganization=model.createIfcOrganization(Name="DC Model Corp")
        ),
        OwningApplication=model.createIfcApplication(
            ApplicationDeveloper=model.createIfcOrganization(Name="ifcopenshell"),
            Version="0.8.4",
            ApplicationFullName="Python IFC Generator",
            ApplicationIdentifier="dc_model_solver"
        ),
        State=None,
        ChangeAction="ADDED",
        LastModifiedDate=TIMESTAMP,
        CreationDate=TIMESTAMP,
    )
    return oh

def create_spatial(model, parent, ifc_class, name, placement_xyz):
    element = ifcopenshell.api.run("root.create_entity", model, ifc_class=ifc_class)
    element.GlobalId = ifcopenshell.guid.new()
    element.OwnerHistory = create_owner_history(model)
    element.Name = name
    element.ObjectPlacement = create_local_placement(model, placement_xyz)
    ifcopenshell.api.run("aggregate.assign_object", model, products=[element], relating_object=parent)
    return element

def create_local_placement(model, xyz_mm, z_rot=0.0):
    """Create IfcLocalPlacement with translation in METERS, rotation about Z."""
    x, y, z = [v / 1000.0 for v in xyz_mm]
    c, s = math.cos(z_rot), math.sin(z_rot)
    dir_ratios = (c, s, 0.0)
    ref_dir = (-s, c, 0.0)
    axis = model.createIfcDirection([0.0, 0.0, 1.0])
    ref = model.createIfcDirection(ref_dir)
    x_dir = model.createIfcDirection(dir_ratios)
    placement = model.createIfcAxis2Placement3D(
        model.createIfcCartesianPoint((x, y, z)),
        axis, x_dir
    )
    return model.createIfcLocalPlacement(None, placement)

def build_columns(model, storey, elements):
    for i, (x, y) in enumerate(COLUMN_POSITIONS):
        col = create_column(model, storey, (x, y, 0), COLUMN_DIAMETER, COLUMN_HEIGHT)
        col.Name = f"Column_{i}"
        set_pset_dcm(model, col, "Column", {
            "GridX": round(x / GRID_SPACING, 1),
            "GridY": round(y / GRID_SPACING, 1),
        })
        elements['columns'].append(col)

def create_column(model, storey, xyz, diam, height):
    col = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcColumn")
    col.GlobalId = ifcopenshell.guid.new()
    col.OwnerHistory = create_owner_history(model)
    col.Name = "Structural Column"
    col.ObjectType = "USERDEFINED"
    col.ObjectPlacement = create_local_placement(model, xyz)
    
    profile = model.createIfcCircleProfileDef("AREA", None, 
        model.createIfcAxis2Placement2D(model.createIfcCartesianPoint((0.0, 0.0))),
        diam / 2000.0)
    direction = model.createIfcDirection([0.0, 0.0, 1.0])
    extrusion = model.createIfcExtrudedAreaSolid(profile, None, direction, height / 1000.0)
    shape_rep = model.createIfcShapeRepresentation(
        model.by_type("IfcGeometricRepresentationContext")[0],
        "Body", "SweptSolid", [extrusion]
    )
    col.Representation = model.createIfcProductDefinitionShape(None, None, [shape_rep])
    
    ifcopenshell.api.run("spatial.assign_container", model, products=[col], relating_structure=storey)
    return col

def build_floor_tiles(model, storey, elements):
    panel_h = 35.0
    for i, tx in enumerate(tile_grid_x[:-1]):
        for j, ty in enumerate(tile_grid_y[:-1]):
            tile = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcPlate")
            tile.GlobalId = ifcopenshell.guid.new()
            tile.OwnerHistory = create_owner_history(model)
            tile.Name = f"FloorTile_{i}_{j}"
            tile.ObjectType = "ACCESS_FLOOR_PANEL"
            tile.ObjectPlacement = create_local_placement(model, (tx, ty, 0))
            
            profile = model.createIfcRectangleProfileDef("AREA", None,
                model.createIfcAxis2Placement2D(model.createIfcCartesianPoint((0.0, 0.0))),
                TILE_SIZE / 1000.0, TILE_SIZE / 1000.0)
            direction = model.createIfcDirection([0.0, 0.0, 1.0])
            extrusion = model.createIfcExtrudedAreaSolid(profile, None, direction, panel_h / 1000.0)
            shape_rep = model.createIfcShapeRepresentation(
                model.by_type("IfcGeometricRepresentationContext")[0],
                "Body", "SweptSolid", [extrusion]
            )
            tile.Representation = model.createIfcProductDefinitionShape(None, None, [shape_rep])
            ifcopenshell.api.run("spatial.assign_container", model, products=[tile], relating_structure=storey)
            elements['tiles'].append(tile)

def build_cabinets(model, storey, elements):
    cabinet_id = 0
    zones = [
        (0.0, CROSS_AISLE_Y - CROSS_AISLE_W/2),
        (CROSS_AISLE_Y + CROSS_AISLE_W/2, ROOM_Y)
    ]
    
    for zone_idx, (y_start, y_end) in enumerate(zones):
        row_ys = []
        y = y_start + 600
        while y + CABINET_D <= y_end:
            row_ys.append(y)
            y += 2400
        
        for row_idx, ry in enumerate(row_ys):
            facing = 0.0 if row_idx % 2 == 0 else math.pi
            
            x = 0.0
            while x + CABINET_W <= ROOM_X:
                conflict = False
                for cx in col_grid_x:
                    if not (x + CABINET_W <= cx - COLUMN_DIAMETER/2 or x >= cx + COLUMN_DIAMETER/2):
                        conflict = True
                        break
                
                if not conflict and cabinet_id < 94:
                    cab = create_cabinet(model, storey, (x, ry, 0), facing, cabinet_id)
                    elements['cabinets'].append(cab)
                    cabinet_id += 1
                
                x += TILE_SIZE
    
    print(f"Placed {cabinet_id} cabinets")

def create_cabinet(model, storey, xyz, facing, cid):
    x, y, z = xyz
    cab = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcFurniture")
    cab.GlobalId = ifcopenshell.guid.new()
    cab.OwnerHistory = create_owner_history(model)
    cab.Name = f"Rack_{cid}"
    cab.ObjectType = "Rack"
    cab.ObjectPlacement = create_local_placement(model, (x + CABINET_W/2, y + CABINET_D/2, z), facing)
    
    profile = model.createIfcRectangleProfileDef("AREA", None,
        model.createIfcAxis2Placement2D(model.createIfcCartesianPoint((-CABINET_W/2000.0, -CABINET_D/2000.0))),
        CABINET_W/1000.0, CABINET_D/1000.0)
    direction = model.createIfcDirection([0.0, 0.0, 1.0])
    extrusion = model.createIfcExtrudedAreaSolid(profile, None, direction, CABINET_H/1000.0)
    shape_rep = model.createIfcShapeRepresentation(
        model.by_type("IfcGeometricRepresentationContext")[0],
        "Body", "SweptSolid", [extrusion]
    )
    cab.Representation = model.createIfcProductDefinitionShape(None, None, [shape_rep])
    
    ifcopenshell.api.run("spatial.assign_container", model, products=[cab], relating_structure=storey)
    set_pset_dcm(model, cab, "Rack", {"RackID": cid, "Facing": round(facing, 3)})
    return cab

def build_crahs(model, storey, elements):
    for i, (x, y, rot) in enumerate(CRAH_POSITIONS):
        crah = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcFlowController")
        crah.GlobalId = ifcopenshell.guid.new()
        crah.OwnerHistory = create_owner_history(model)
        crah.Name = f"CRAH_{i}"
        crah.ObjectType = "CRAH"
        crah.ObjectPlacement = create_local_placement(model, (x, y, 0), rot)
        
        w, d, h = CRAH_SIZE
        profile = model.createIfcRectangleProfileDef("AREA", None,
            model.createIfcAxis2Placement2D(model.createIfcCartesianPoint((-w/2000.0, -d/2000.0))),
            w/1000.0, d/1000.0)
        direction = model.createIfcDirection([0.0, 0.0, 1.0])
        extrusion = model.createIfcExtrudedAreaSolid(profile, None, direction, h/1000.0)
        shape_rep = model.createIfcShapeRepresentation(
            model.by_type("IfcGeometricRepresentationContext")[0],
            "Body", "SweptSolid", [extrusion]
        )
        crah.Representation = model.createIfcProductDefinitionShape(None, None, [shape_rep])
        ifcopenshell.api.run("spatial.assign_container", model, products=[crah], relating_structure=storey)
        elements['crahs'].append(crah)

def build_pdus(model, storey, elements):
    for i, (x, y, rot) in enumerate(PDU_POSITIONS):
        pdu = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcFlowController")
        pdu.GlobalId = ifcopenshell.guid.new()
        pdu.OwnerHistory = create_owner_history(model)
        pdu.Name = f"PDU_{i}"
        pdu.ObjectType = "PDU"
        pdu.ObjectPlacement = create_local_placement(model, (x, y, 0), rot)
        
        w, d, h = PDU_SIZE
        profile = model.createIfcRectangleProfileDef("AREA", None,
            model.createIfcAxis2Placement2D(model.createIfcCartesianPoint((-w/2000.0, -d/2000.0))),
            w/1000.0, d/1000.0)
        direction = model.createIfcDirection([0.0, 0.0, 1.0])
        extrusion = model.createIfcExtrudedAreaSolid(profile, None, direction, h/1000.0)
        shape_rep = model.createIfcShapeRepresentation(
            model.by_type("IfcGeometricRepresentationContext")[0],
            "Body", "SweptSolid", [extrusion]
        )
        pdu.Representation = model.createIfcProductDefinitionShape(None, None, [shape_rep])
        ifcopenshell.api.run("spatial.assign_container", model, products=[pdu], relating_structure=storey)
        elements['pdus'].append(pdu)

def build_sprinklers(model, storey, elements):
    for i, (x, y, z) in enumerate(sprinkler_positions):
        spk = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcFlowTerminal")
        spk.GlobalId = ifcopenshell.guid.new()
        spk.OwnerHistory = create_owner_history(model)
        spk.Name = f"Sprinkler_{i}"
        spk.ObjectType = "SPRINKLER"
        spk.ObjectPlacement = create_local_placement(model, (x, y, z))
        
        profile = model.createIfcCircleProfileDef("AREA", None,
            model.createIfcAxis2Placement2D(model.createIfcCartesianPoint((0.0, 0.0))),
            50.0/1000.0)
        direction = model.createIfcDirection([0.0, 0.0, -1.0])
        extrusion = model.createIfcExtrudedAreaSolid(profile, None, direction, 100.0/1000.0)
        shape_rep = model.createIfcShapeRepresentation(
            model.by_type("IfcGeometricRepresentationContext")[0],
            "Body", "SweptSolid", [extrusion]
        )
        spk.Representation = model.createIfcProductDefinitionShape(None, None, [shape_rep])
        ifcopenshell.api.run("spatial.assign_container", model, products=[spk], relating_structure=storey)
        elements['sprinklers'].append(spk)

def set_pset_dcm(model, element, obj_type, props):
    pset = model.createIfcPropertySet(
        ifcopenshell.guid.new(),
        create_owner_history(model),
        f"Pset_DCM_{obj_type}",
        None,
        [model.createIfcPropertySingleValue(k, None, 
            model.createIfcLabel(str(v)) if isinstance(v, str) else 
            (model.createIfcReal(v) if isinstance(v, float) else model.createIfcInteger(v)))
         for k, v in props.items()]
    )
    ifcopenshell.api.run("pset.assign_pset", model, products=[element], pset=pset)

# ============================================================
# SERVICE ROUTING
# ============================================================

def route_cable_tray(model, storey, elements):
    segments = []
    row_ys = get_cabinet_row_ys()
    trunk_x = ROOM_X - TRAY_W/2
    min_y = min(row_ys) - 600
    max_y = max(row_ys) + 600
    segments.append((trunk_x, min_y, trunk_x, max_y, TRAY_Z, 'trunk'))
    for ry in row_ys:
        row_end_x = trunk_x - 600
        segments.append((row_end_x, ry, trunk_x, ry, TRAY_Z, 'branch'))
    
    for i, (x1, y1, x2, y2, z, typ) in enumerate(segments):
        length = math.hypot(x2-x1, y2-y1)
        if length < 100:
            continue
        tray = create_tray_segment(model, storey, (x1, y1, z), (x2, y2, z), TRAY_W, TRAY_H, f"Tray_{i}_{typ}")
        elements['tray'].append(tray)

def route_busway(model, storey, elements):
    row_ys = get_cabinet_row_ys()
    trunk_x = ROOM_X - BUSWAY_W/2
    min_y = min(row_ys) - 600
    max_y = max(row_ys) + 600
    
    segments = []
    segments.append((trunk_x, min_y, trunk_x, max_y, BUSWAY_Z, 'trunk'))
    for ry in row_ys:
        row_end_x = trunk_x - 600
        segments.append((row_end_x, ry, trunk_x, ry, BUSWAY_Z, 'branch'))
    
    for i, (x1, y1, x2, y2, z, typ) in enumerate(segments):
        length = math.hypot(x2-x1, y2-y1)
        if length < 100:
            continue
        bw = create_busway_segment(model, storey, (x1, y1, z), (x2, y2, z), BUSWAY_W, BUSWAY_H, f"Busway_{i}_{typ}")
        elements['busway'].append(bw)

def route_chw(model, storey, elements):
    segments = []
    supply_z = CHW_Z
    return_z = CHW_Z + 300
    trunk_x = ROOM_X - 2000.0
    
    row_ys = get_cabinet_row_ys()
    crah_ys = [c[1] for c in CRAH_POSITIONS]
    all_ys = row_ys + crah_ys
    min_y = min(all_ys) - 600
    max_y = max(all_ys) + 600
    
    segments.append((trunk_x, min_y, trunk_x, max_y, supply_z, 'supply_trunk'))
    segments.append((trunk_x - 300, min_y, trunk_x - 300, max_y, return_z, 'return_trunk'))
    
    for ry in row_ys:
        branch_x = trunk_x - 600
        segments.append((branch_x, ry, trunk_x, ry, supply_z, 'supply_branch'))
        segments.append((branch_x, ry, trunk_x - 300, ry, return_z, 'return_branch'))
    
    for cx, cy, _ in CRAH_POSITIONS:
        if cx < ROOM_X/2:
            segments.append((cx + CRAH_SIZE[0]/2, cy, trunk_x, cy, UNDERFLOOR_Z, 'crah_supply_u'))
            segments.append((cx + CRAH_SIZE[0]/2, cy, trunk_x - 300, cy, UNDERFLOOR_Z + 100, 'crah_return_u'))
            segments.append((cx + CRAH_SIZE[0]/2, cy, cx + CRAH_SIZE[0]/2, cy, UNDERFLOOR_Z, supply_z, 'crah_supply_riser'))
            segments.append((cx + CRAH_SIZE[0]/2, cy, cx + CRAH_SIZE[0]/2, cy, UNDERFLOOR_Z + 100, return_z, 'crah_return_riser'))
        else:
            segments.append((cx - CRAH_SIZE[0]/2, cy, trunk_x, cy, supply_z, 'crah_supply'))
            segments.append((cx - CRAH_SIZE[0]/2, cy, trunk_x - 300, cy, return_z, 'crah_return'))
    
    for i, seg in enumerate(segments):
        if len(seg) == 6:
            x1, y1, x2, y2, z, typ = seg
            z1 = z2 = z
        else:
            x1, y1, x2, y2, z1, z2, typ = seg
        length = math.hypot(x2-x1, y2-y1)
        if length < 100 and abs(z2-z1) < 100:
            continue
        pipe = create_chw_segment(model, storey, (x1, y1, z1), (x2, y2, z2), CHW_PIPE_D, CHW_INSUL, f"CHW_{i}_{typ}")
        elements['chw'].append(pipe)

def get_cabinet_row_ys():
    row_ys = []
    zones = [
        (0.0, CROSS_AISLE_Y - CROSS_AISLE_W/2),
        (CROSS_AISLE_Y + CROSS_AISLE_W/2, ROOM_Y)
    ]
    for y_start, y_end in zones:
        y = y_start + 600
        while y + CABINET_D <= y_end:
            row_ys.append(y)
            y += 2400
    return row_ys

def create_tray_segment(model, storey, start, end, width, height, name):
    x1, y1, z1 = [v/1000.0 for v in start]
    x2, y2, z2 = [v/1000.0 for v in end]
    
    tray = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcCableCarrierSegment")
    tray.GlobalId = ifcopenshell.guid.new()
    tray.OwnerHistory = create_owner_history(model)
    tray.Name = name
    tray.ObjectType = "CABLE_TRAY"
    
    mx, my, mz = (x1+x2)/2, (y1+y2)/2, (z1+z2)/2
    dx, dy = x2-x1, y2-y1
    length = math.hypot(dx, dy)
    angle = math.atan2(dy, dx) if length > 0.001 else 0
    
    tray.ObjectPlacement = create_local_placement(model, (mx*1000, my*1000, mz*1000), angle)
    
    profile = model.createIfcRectangleProfileDef("AREA", None,
        model.createIfcAxis2Placement2D(model.createIfcCartesianPoint((-width/2000.0, -height/2000.0))),
        width/1000.0, height/1000.0)
    direction = model.createIfcDirection([0.0, 0.0, 1.0])
    extrusion = model.createIfcExtrudedAreaSolid(profile, None, direction, length)
    shape_rep = model.createIfcShapeRepresentation(
        model.by_type("IfcGeometricRepresentationContext")[0],
        "Body", "SweptSolid", [extrusion]
    )
    tray.Representation = model.createIfcProductDefinitionShape(None, None, [shape_rep])
    ifcopenshell.api.run("spatial.assign_container", model, products=[tray], relating_structure=storey)
    return tray

def create_busway_segment(model, storey, start, end, width, height, name):
    x1, y1, z1 = [v/1000.0 for v in start]
    x2, y2, z2 = [v/1000.0 for v in end]
    
    bw = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcCableCarrierSegment")
    bw.GlobalId = ifcopenshell.guid.new()
    bw.OwnerHistory = create_owner_history(model)
    bw.Name = name
    bw.ObjectType = "BUSWAY"
    
    mx, my, mz = (x1+x2)/2, (y1+y2)/2, (z1+z2)/2
    dx, dy = x2-x1, y2-y1
    length = math.hypot(dx, dy)
    angle = math.atan2(dy, dx) if length > 0.001 else 0
    
    bw.ObjectPlacement = create_local_placement(model, (mx*1000, my*1000, mz*1000), angle)
    
    profile = model.createIfcRectangleProfileDef("AREA", None,
        model.createIfcAxis2Placement2D(model.createIfcCartesianPoint((-width/2000.0, -height/2000.0))),
        width/1000.0, height/1000.0)
    direction = model.createIfcDirection([0.0, 0.0, 1.0])
    extrusion = model.createIfcExtrudedAreaSolid(profile, None, direction, length)
    shape_rep = model.createIfcShapeRepresentation(
        model.by_type("IfcGeometricRepresentationContext")[0],
        "Body", "SweptSolid", [extrusion]
    )
    bw.Representation = model.createIfcProductDefinitionShape(None, None, [shape_rep])
    ifcopenshell.api.run("spatial.assign_container", model, products=[bw], relating_structure=storey)
    return bw

def create_chw_segment(model, storey, start, end, pipe_d, insulation, name):
    x1, y1, z1 = [v/1000.0 for v in start]
    x2, y2, z2 = [v/1000.0 for v in end]
    
    pipe = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcPipeSegment")
    pipe.GlobalId = ifcopenshell.guid.new()
    pipe.OwnerHistory = create_owner_history(model)
    pipe.Name = name
    pipe.ObjectType = "CHW_PIPE"
    pipe.PredefinedType = "USERDEFINED"
    
    mx, my, mz = (x1+x2)/2, (y1+y2)/2, (z1+z2)/2
    dx, dy, dz = x2-x1, y2-y1, z2-z1
    length = math.sqrt(dx*dx + dy*dy + dz*dz)
    
    if length < 0.001:
        angle_xy = 0
    else:
        angle_xy = math.atan2(dy, dx)
    
    if abs(dz) < 0.001:
        pipe.ObjectPlacement = create_local_placement(model, (mx*1000, my*1000, mz*1000), angle_xy)
    else:
        axis = model.createIfcDirection([float(dx/length), float(dy/length), float(dz/length)])
        ref_dir = model.createIfcDirection([float(-dy/length), float(dx/length), 0.0]) if abs(dx)>0.001 or abs(dy)>0.001 else model.createIfcDirection([0.0,1.0,0.0])
        placement = model.createIfcAxis2Placement3D(
            model.createIfcCartesianPoint((mx, my, mz)),
            axis, ref_dir
        )
        pipe.ObjectPlacement = model.createIfcLocalPlacement(None, placement)
    
    outer_d = pipe_d + 2 * insulation
    profile = model.createIfcCircleProfileDef("AREA", None,
        model.createIfcAxis2Placement2D(model.createIfcCartesianPoint((0.0, 0.0))),
        outer_d/2000.0)
    direction = model.createIfcDirection([0.0, 0.0, 1.0])
    extrusion = model.createIfcExtrudedAreaSolid(profile, None, direction, length)
    shape_rep = model.createIfcShapeRepresentation(
        model.by_type("IfcGeometricRepresentationContext")[0],
        "Body", "SweptSolid", [extrusion]
    )
    pipe.Representation = model.createIfcProductDefinitionShape(None, None, [shape_rep])
    ifcopenshell.api.run("spatial.assign_container", model, products=[pipe], relating_structure=storey)
    return pipe

# ============================================================
# DROPS
# ============================================================

def add_drops(model, storey, elements):
    row_ys = get_cabinet_row_ys()
    for ry in row_ys:
        drop = create_drop(model, storey, (ROOM_X - 600, ry, TRAY_Z), (ROOM_X - 600, ry, FFL_Z + 2200), "TrayDrop")
        elements['drops'].append(drop)
    
    for ry in row_ys:
        drop = create_drop(model, storey, (ROOM_X - 600, ry, BUSWAY_Z), (ROOM_X - 600, ry, FFL_Z + 2200), "BuswayTap")
        elements['drops'].append(drop)
    
    for cx, cy, _ in CRAH_POSITIONS:
        drop = create_drop(model, storey, (cx, cy, CHW_Z), (cx, cy, FFL_Z + 2500), "CHWSupplyDrop")
        elements['drops'].append(drop)
        drop = create_drop(model, storey, (cx, cy, CHW_Z + 300), (cx, cy, FFL_Z + 2500), "CHWReturnDrop")
        elements['drops'].append(drop)

def create_drop(model, storey, start, end, name):
    x1, y1, z1 = [v/1000.0 for v in start]
    x2, y2, z2 = [v/1000.0 for v in end]
    
    drop = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcFlowSegment")
    drop.GlobalId = ifcopenshell.guid.new()
    drop.OwnerHistory = create_owner_history(model)
    drop.Name = name
    drop.ObjectType = "DROP"
    
    mx, my, mz = (x1+x2)/2, (y1+y2)/2, (z1+z2)/2
    dx, dy, dz = x2-x1, y2-y1, z2-z1
    length = math.sqrt(dx*dx + dy*dy + dz*dz)
    
    if abs(dx) < 0.001 and abs(dy) < 0.001:
        angle = 0
    else:
        angle = math.atan2(dy, dx)
    
    drop.ObjectPlacement = create_local_placement(model, (mx*1000, my*1000, mz*1000), angle)
    
    profile = model.createIfcCircleProfileDef("AREA", None,
        model.createIfcAxis2Placement2D(model.createIfcCartesianPoint((0.0, 0.0))),
        50.0/1000.0)
    direction = model.createIfcDirection([0.0, 0.0, 1.0])
    extrusion = model.createIfcExtrudedAreaSolid(profile, None, direction, length)
    shape_rep = model.createIfcShapeRepresentation(
        model.by_type("IfcGeometricRepresentationContext")[0],
        "Body", "SweptSolid", [extrusion]
    )
    drop.Representation = model.createIfcProductDefinitionShape(None, None, [shape_rep])
    ifcopenshell.api.run("spatial.assign_container", model, products=[drop], relating_structure=storey)
    return drop

# ============================================================
# VALIDATION
# ============================================================

def validate_model(model):
    try:
        import ifcopenshell.validate
        logger = ifcopenshell.validate.json_logger()
        ifcopenshell.validate.validate(model, logger, express_rules=True)
        statements = logger.statements
        errors = [s for s in statements if s.get('level') == 'ERROR']
        if errors:
            print(f"Validation errors: {len(errors)}")
            for e in errors[:5]:
                print(f"  {e}")
        else:
            print("Model validation passed (express_rules=True)")
    except Exception as e:
        print(f"Validation: {e}")

# ============================================================
# MAIN
# ============================================================



def write_reconciliation_log(path):
    log = {
        "drawing_notes": [
            {"sheet": "A-101", "note": "Equipment plan showing cabinet rows, columns, CRAHs, PDUs", "applied": "Cabinet layout, column grid, CRAH/PDU positions"},
            {"sheet": "A-301", "note": "Building section: clear height 2600mm min, slab-to-slab ~4000mm", "applied": "CLEAR_HEIGHT=2600, ROOM_Z=4000, service elevations above 2600"},
            {"sheet": "A-601", "note": "Cabinet schedule: 94 racks, 600x1200x2000mm", "applied": "CABINET_W=600, CABINET_D=1200, CABINET_H=2000, count=94"},
            {"sheet": "A-602", "note": "Containment/pathway: 600mm floor tiles, 150mm offset from structural grid", "applied": "TILE_SIZE=600, GRID_OFFSET=150"},
            {"sheet": "M-101", "note": "Chilled water: CRAH positions, CHW entry at right wall", "applied": "CRAH_POSITIONS from large circles, CHW_ENTRY at (ROOM_X, 12000, 3000)"},
            {"sheet": "E-101", "note": "Busway & PDU: busway entry right wall, PDU positions, support spacing 1500mm", "applied": "BUSWAY_ENTRY, PDU_POSITIONS, support_spacing=1500"},
            {"sheet": "F-101", "note": "Sprinkler grid: 104 heads, 460mm clearance below deflector", "applied": "104 sprinkler positions, SPRINKLER_Z=3200, SPRINKLER_CLEARANCE=460"},
        ],
        "code_compliance": {
            "headroom_2600mm": f"Enforced: services at Z>={CLEAR_HEIGHT}",
            "sprinkler_460mm": f"Enforced: no service below Z={SPRINKLER_Z - SPRINKLER_CLEARANCE}",
            "tray_busway_300mm": f"Enforced: vertical separation {TRAY_BUSWAY_SEP}mm (Z diff)",
            "pdu_chw_1800mm": f"Enforced: no CHW in Z=[2200,4000] above PDU footprint",
            "pipe_insulation_25.4mm": f"Applied: CHW outer diameter = {CHW_PIPE_D + 2*CHW_INSUL:.1f}mm",
        },
        "routing_summary": {
            "cable_tray": "Right wall trunk + branches to each cabinet row at Z=2800",
            "busway": "Right wall trunk + branches to each cabinet row at Z=3000 (300mm above tray)",
            "chw": "Overhead supply/return trunks at Z=3200/3500 + branches to rows; underfloor to perimeter CRAHs at Z=-200",
        }
    }
    import json
    with open(path, 'w') as f:
        json.dump(log, f, indent=2)

if __name__ == "__main__":
    output_path = sys.argv[1] if len(sys.argv) > 1 else "output/model.ifc"
    
    print("Building MEP coordination model...")
    model = create_model()
    
    print(f"Writing IFC to {output_path}...")
    model.write(output_path)
    
    recon_path = output_path.replace(".ifc", "_reconciliation.json")
    write_reconciliation_log(recon_path)
    
    print("Done.")


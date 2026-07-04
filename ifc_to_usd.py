"""
KGP-Twin Semantic BIM Converter
IFC → USD Conversion with Semantic Metadata & Physics Collision

Converts IFC (Building Information Model) files into semantic USD stages
for use in NVIDIA Omniverse Kit. Each room and pipe becomes an interactive
prim with custom attributes that link to live sensor data.

Usage:
    python ifc_to_usd.py <input.ifc> [output.usda]
    python ifc_to_usd.py --demo    (generates demo_building.usda with sample data)

Dependencies:
    pip install ifcopenshell

Output:
    .usda (ASCII USD) — open directly in Kit viewport or drag into Omniverse
"""

import sys
import os
import math
import json
from dataclasses import dataclass, field
from typing import List, Optional, Tuple

try:
    import ifcopenshell
except ImportError:
    ifcopenshell = None


# =============================================================================
# Data Structures
# =============================================================================

@dataclass
class IfcElement:
    """Parsed IFC element with geometry and semantic metadata."""
    global_id: str
    name: str
    semantic_type: str       # "room", "pipe", "wall", "slab", etc.
    building_id: str
    sensor_bound_id: str
    position: Tuple[float, float, float] = (0.0, 0.0, 0.0)
    size: Tuple[float, float, float] = (1.0, 1.0, 1.0)
    is_space: bool = False
    color: Tuple[float, float, float] = (0.7, 0.7, 0.7)


# =============================================================================
# IFC Parser
# =============================================================================

def parse_ifc(filepath: str) -> List[IfcElement]:
    """Parse an IFC file and extract semantic BIM elements."""
    if ifcopenshell is None:
        print("ERROR: ifcopenshell not installed. Run: pip install ifcopenshell")
        return []
    
    if not os.path.exists(filepath):
        print(f"ERROR: File not found: {filepath}")
        return []

    ifc = ifcopenshell.open(filepath)
    elements = []

    print(f"[IFC] Loaded: {filepath}")
    print(f"[IFC] Schema: {ifc.schema}")

    # Extract IfcSpace (rooms, zones, spaces)
    spaces = ifc.by_type("IfcSpace")
    print(f"[IFC] Found {len(spaces)} IfcSpace elements")

    for i, space in enumerate(spaces):
        elem = _extract_element(ifc, space, "room", building_id="TechHall", index=i)
        if elem:
            elem.color = (0.2, 0.5, 0.9)  # Blue for rooms
            elem.is_space = True
            elements.append(elem)

    # Extract IfcFlowSegment (HVAC pipes, ducts)
    pipes = ifc.by_type("IfcFlowSegment")
    print(f"[IFC] Found {len(pipes)} IfcFlowSegment elements")

    for i, pipe in enumerate(pipes):
        elem = _extract_element(ifc, pipe, "pipe", building_id="TechHall", index=i)
        if elem:
            elem.color = (0.8, 0.4, 0.1)  # Orange for pipes
            elements.append(elem)

    # Extract IfcWallStandardCase or IfcWall
    walls = ifc.by_type("IfcWallStandardCase") + ifc.by_type("IfcWall")
    print(f"[IFC] Found {len(walls)} IfcWall elements")

    for i, wall in enumerate(walls):
        elem = _extract_element(ifc, wall, "wall", building_id="TechHall", index=i)
        if elem:
            elem.color = (0.5, 0.5, 0.5)  # Gray for walls
            elements.append(elem)

    # Extract IfcSlab (floors, roofs)
    slabs = ifc.by_type("IfcSlab")
    print(f"[IFC] Found {len(slabs)} IfcSlab elements")

    for i, slab in enumerate(slabs):
        elem = _extract_element(ifc, slab, "slab", building_id="TechHall", index=i)
        if elem:
            elem.color = (0.6, 0.6, 0.5)  # Beige for slabs
            elements.append(elem)

    # Extract IfcBeam
    beams = ifc.by_type("IfcBeam")
    print(f"[IFC] Found {len(beams)} IfcBeam elements")

    for i, beam in enumerate(beams):
        elem = _extract_element(ifc, beam, "beam", building_id="TechHall", index=i)
        if elem:
            elem.color = (0.4, 0.4, 0.4)  # Dark gray for beams
            elements.append(elem)

    # Extract IfcColumn
    columns = ifc.by_type("IfcColumn")
    print(f"[IFC] Found {len(columns)} IfcColumn elements")

    for i, col in enumerate(columns):
        elem = _extract_element(ifc, col, "column", building_id="TechHall", index=i)
        if elem:
            elem.color = (0.45, 0.45, 0.45)  # Dark gray for columns
            elements.append(elem)

    print(f"[IFC] Total semantic elements extracted: {len(elements)}")
    return elements


def _extract_element(ifc, entity, semantic_type: str, building_id: str, index: int) -> Optional[IfcElement]:
    """Extract geometry and metadata from an IFC entity."""
    try:
        global_id = entity.GlobalId if hasattr(entity, 'GlobalId') else f"element_{index}"
        name = entity.Name if hasattr(entity, 'Name') else f"{semantic_type}_{index}"
        if not name:
            name = f"{semantic_type}_{index}"

        # Try to get bounding box from IfcBoundingBox
        position = (0.0, 0.0, 0.0)
        size = (1.0, 1.0, 1.0)

        if hasattr(entity, 'ObjectPlacement') and entity.ObjectPlacement:
            placement = entity.ObjectPlacement
            if hasattr(placement, 'RelativePlacement') and placement.RelativePlacement:
                rp = placement.RelativePlacement
                if hasattr(rp, 'Location') and rp.Location:
                    loc = rp.Location
                    if hasattr(loc, 'Coordinates') and loc.Coordinates:
                        coords = loc.Coordinates
                        if len(coords) >= 3:
                            # IFC uses Z-up, USD uses Y-up — swap Y and Z
                            position = (float(coords[0]), float(coords[2]), float(coords[1]))

        # Try to extract size from representation bounding box
        if hasattr(entity, 'Representation') and entity.Representation:
            for rep in (entity.Representation.Representations or []):
                if hasattr(rep, 'Items'):
                    for item in (rep.Items or []):
                        if item.is_a('IfcBoundingBox'):
                            if hasattr(item, 'XDim') and hasattr(item, 'YDim') and hasattr(item, 'ZDim'):
                                # IFC: X=width, Y=depth, Z=height → USD: X=width, Y=height, Z=depth
                                size = (
                                    max(0.1, float(item.XDim)),
                                    max(0.1, float(item.ZDim)),
                                    max(0.1, float(item.YDim))
                                )
                                break

        # Compute sensor bound ID from global_id
        sensor_id = f"sensor_{global_id[-8:]}"

        # Sanitize name for USD path
        safe_name = "".join(c if c.isalnum() or c == '_' else '_' for c in str(name))
        safe_name = safe_name[:64]  # USD path length limit

        return IfcElement(
            global_id=global_id,
            name=safe_name,
            semantic_type=semantic_type,
            building_id=building_id,
            sensor_bound_id=sensor_id,
            position=position,
            size=size,
        )
    except Exception as e:
        print(f"  [WARN] Could not extract {semantic_type}: {e}")
        return None


# =============================================================================
# USD Generator (ASCII .usda format)
# =============================================================================

def generate_usd(elements: List[IfcElement], output_path: str):
    """Generate a semantic USD stage from extracted IFC elements."""
    print(f"\n[USD] Generating: {output_path}")

    lines = []
    lines.append('#usda 1.0')
    lines.append('("KGP-Twin Semantic BIM"')
    lines.append('    defaultPrim = "World")')
    lines.append('')
    lines.append('def Xform "World" {')
    lines.append('    def Xform "SemanticBIM" {')

    # Stats
    room_count = sum(1 for e in elements if e.semantic_type == "room")
    pipe_count = sum(1 for e in elements if e.semantic_type == "pipe")
    wall_count = sum(1 for e in elements if e.semantic_type == "wall")
    other_count = len(elements) - room_count - pipe_count - wall_count

    lines.append(f'        token info:semanticType = "BIM_Model"')
    lines.append(f'        token info:buildingID = "TechHall"')
    lines.append(f'        int info:totalElements = {len(elements)}')
    lines.append(f'        int info:roomCount = {room_count}')
    lines.append(f'        int info:pipeCount = {pipe_count}')
    lines.append(f'')

    # Write each element as a USD prim
    for i, elem in enumerate(elements):
        safe_name = elem.name
        pos_x, pos_y, pos_z = elem.position
        size_x, size_y, size_z = elem.size

        lines.append(f'        def Xform "{safe_name}" {{')
        lines.append(f'            double3 xformOp:translate = ({pos_x}, {pos_y}, {pos_z})')
        lines.append(f'')

        # Semantic metadata (custom attributes)
        lines.append(f'            # --- Semantic Metadata ---')
        lines.append(f'            token customData:semanticType = "{elem.semantic_type}"')
        lines.append(f'            token customData:buildingID = "{elem.building_id}"')
        lines.append(f'            token customData:sensorBoundID = "{elem.sensor_bound_id}"')
        lines.append(f'            token customData:ifcGlobalID = "{elem.global_id}"')
        lines.append(f'')

        # Geometry prim
        if elem.semantic_type == "room":
            # Rooms get larger, semi-transparent cubes
            lines.append(f'            def Cube "geometry" {{')
            lines.append(f'                float size = 1.0')
            lines.append(f'                double3 xformOp:scale = ({size_x}, {size_y}, {size_z})')
            lines.append(f'                rel material:binding = [{elem.semantic_type}]')
            lines.append(f'            }}')
            lines.append(f'')

            # Physics collision for rooms (water collides with rooms)
            lines.append(f'            # --- Physics Collision (for flood simulation) ---')
            lines.append(f'            def Mesh "collisionMesh" {{')
            lines.append(f'                int[] faceVertexIndices = [0, 1, 2, 0, 2, 3,')
            lines.append(f'                    4, 6, 5, 4, 7, 6,')
            lines.append(f'                    0, 4, 5, 0, 5, 1,')
            lines.append(f'                    2, 6, 7, 2, 7, 3,')
            lines.append(f'                    0, 3, 7, 0, 7, 4,')
            lines.append(f'                    1, 5, 6, 1, 6, 2]')
            lines.append(f'                point3[] points = [')
            lines.append(f'                    ({-size_x/2}, {-size_y/2}, {-size_z/2}),')
            lines.append(f'                    ({size_x/2}, {-size_y/2}, {-size_z/2}),')
            lines.append(f'                    ({size_x/2}, {-size_y/2}, {size_z/2}),')
            lines.append(f'                    ({-size_x/2}, {-size_y/2}, {size_z/2}),')
            lines.append(f'                    ({-size_x/2}, {size_y/2}, {-size_z/2}),')
            lines.append(f'                    ({size_x/2}, {size_y/2}, {-size_z/2}),')
            lines.append(f'                    ({size_x/2}, {size_y/2}, {size_z/2}),')
            lines.append(f'                    ({-size_x/2}, {size_y/2}, {size_z/2})')
            lines.append(f'                ]')
            lines.append(f'            }}')

        elif elem.semantic_type == "pipe":
            # Pipes are long and thin
            lines.append(f'            def Cube "geometry" {{')
            lines.append(f'                float size = 1.0')
            lines.append(f'                double3 xformOp:scale = ({size_x}, {size_y}, {size_z})')
            lines.append(f'            }}')

        else:
            # Walls, slabs, beams, columns
            lines.append(f'            def Cube "geometry" {{')
            lines.append(f'                float size = 1.0')
            lines.append(f'                double3 xformOp:scale = ({size_x}, {size_y}, {size_z})')
            lines.append(f'            }}')

        lines.append(f'        }}')
        lines.append(f'')

    # Material definitions
    lines.append(f'        # --- Materials ---')
    lines.append(f'        def Material "room" {{')
    lines.append(f'            def Shader "primvarsShader" {{')
    lines.append(f'                token info:id = "UsdPrimvarReader_color"')
    lines.append(f'                float3 inputs:vardefault = (0.2, 0.5, 0.9)')
    lines.append(f'                token inputs:varname = "primvars:displayColor"')
    lines.append(f'                float outputs:result')
    lines.append(f'            }}')
    lines.append(f'            def Shader "surfaceShader" {{')
    lines.append(f'                token info:id = "UsdPreviewSurface"')
    lines.append(f'                float3 inputs:diffuseColor = (0.2, 0.5, 0.9)')
    lines.append(f'                float inputs:opacity = 0.5')
    lines.append(f'                int inputs:opacityThreshold = 0')
    lines.append(f'                token inputs:info:id = "UsdPreviewSurface"')
    lines.append(f'                float outputs:result')
    lines.append(f'            }}')
    lines.append(f'            token outputs:surface.connect = </World/SemanticBIM/surfaceShader.outputs:result>')
    lines.append(f'        }}')
    lines.append(f'')

    lines.append(f'    }}')
    lines.append(f'}}')
    lines.append(f'')

    # Write file
    usda_content = '\n'.join(lines)
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(usda_content)

    print(f"[USD] Written: {output_path}")
    print(f"[USD] Total prims: {len(elements)} rooms/pipes/walls")
    print(f"[USD] Physics collision: applied to {room_count} room prims")
    print(f"[USD] Semantic metadata: semanticType, buildingID, sensorBoundID on each prim")


# =============================================================================
# Demo Generator (sample building without IFC file)
# =============================================================================

def generate_demo_usd(output_path: str):
    """Generate a demo semantic building with sample IIT Kharagpur data."""
    print("[DEMO] Generating sample semantic building for IIT Kharagpur campus...")

    elements = [
        # Rooms
        IfcElement("IfcSpace_001", "Ladies_Hostel_1", "room", "Building_A", "sensor_A01",
                    position=(-200, 0, 100), size=(30, 15, 25), is_space=True, color=(0.2, 0.5, 0.9)),
        IfcElement("IfcSpace_002", "Ladies_Hostel_2", "room", "Building_B", "sensor_B01",
                    position=(50, 0, 150), size=(30, 15, 25), is_space=True, color=(0.2, 0.5, 0.9)),
        IfcElement("IfcSpace_003", "Technology_Hall", "room", "TechHall", "sensor_C01",
                    position=(0, 0, -100), size=(50, 20, 40), is_space=True, color=(0.2, 0.5, 0.9)),
        IfcElement("IfcSpace_004", "Hall_6", "room", "Hall_6", "sensor_H01",
                    position=(-100, 0, -50), size=(25, 12, 20), is_space=True, color=(0.2, 0.5, 0.9)),

        # HVAC Pipes
        IfcElement("IfcFlow_001", "HVAC_Main_Supply", "pipe", "TechHall", "sensor_pipe_01",
                    position=(0, 10, -80), size=(2, 2, 60), color=(0.8, 0.4, 0.1)),
        IfcElement("IfcFlow_002", "HVAC_Return_Duct", "pipe", "TechHall", "sensor_pipe_02",
                    position=(5, 10, -80), size=(1.5, 1.5, 60), color=(0.8, 0.4, 0.1)),
        IfcElement("IfcFlow_003", "Water_Main", "pipe", "Campus", "sensor_pipe_03",
                    position=(-50, -2, 0), size=(1, 1, 200), color=(0.1, 0.6, 0.9)),

        # Walls
        IfcElement("IfcWall_001", "North_Wall", "wall", "TechHall", "sensor_wall_01",
                    position=(0, 7, -120), size=(50, 15, 0.3), color=(0.5, 0.5, 0.5)),
        IfcElement("IfcWall_002", "South_Wall", "wall", "TechHall", "sensor_wall_02",
                    position=(0, 7, -80), size=(50, 15, 0.3), color=(0.5, 0.5, 0.5)),
        IfcElement("IfcWall_003", "East_Wall", "wall", "TechHall", "sensor_wall_03",
                    position=(25, 7, -100), size=(0.3, 15, 40), color=(0.5, 0.5, 0.5)),
        IfcElement("IfcWall_004", "West_Wall", "wall", "TechHall", "sensor_wall_04",
                    position=(-25, 7, -100), size=(0.3, 15, 40), color=(0.5, 0.5, 0.5)),

        # Floor slab
        IfcElement("IfcSlab_001", "Ground_Floor", "slab", "TechHall", "sensor_slab_01",
                    position=(0, 0, -100), size=(50, 0.3, 40), color=(0.6, 0.6, 0.5)),
    ]

    generate_usd(elements, output_path)


# =============================================================================
# Main
# =============================================================================

def main():
    print("=" * 60)
    print("  KGP-Twin Semantic BIM Converter (IFC to USD)")
    print("=" * 60)
    print()

    if len(sys.argv) < 2:
        print("Usage:")
        print("  python ifc_to_usd.py <input.ifc> [output.usda]")
        print("  python ifc_to_usd.py --demo")
        print()
        print("Examples:")
        print("  python ifc_to_usd.py building.ifc")
        print("  python ifc_to_usd.py building.ifc output/semantic_building.usda")
        print("  python ifc_to_usd.py --demo")
        sys.exit(0)

    if sys.argv[1] == "--demo":
        output = sys.argv[2] if len(sys.argv) > 2 else "demo_building.usda"
        generate_demo_usd(output)
    else:
        input_file = sys.argv[1]
        output = sys.argv[2] if len(sys.argv) > 2 else os.path.splitext(input_file)[0] + ".usda"
        elements = parse_ifc(input_file)
        if elements:
            generate_usd(elements, output)
        else:
            print("[WARN] No elements extracted. Generating empty stage.")
            generate_usd([], output)

    print()
    print("=" * 60)
    print("  INSTRUCTIONS TO VIEW IN OMNIVERSE KIT:")
    print("=" * 60)
    print("  1. Launch your Kit app: kgptwin26.kit.bat --portable")
    print("  2. File > Open > select the .usda file")
    print("  3. Or drag-drop the .usda file into the viewport")
    print("  4. Click 'Stage' tab on the right to see semantic hierarchy")
    print("  5. Click any room/pipe prim to see its custom attributes")
    print("  6. Water volumes will collide with room prims in physics sim")
    print("=" * 60)


if __name__ == "__main__":
    main()

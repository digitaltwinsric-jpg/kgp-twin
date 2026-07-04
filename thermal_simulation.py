"""
KGP-Twin Thermal & Solar Simulation
NVIDIA Omniverse Kit Script Editor Script

Simulates a 24-hour solar cycle and calculates thermal load for each building.
Posts synthetic thermal sensor data to the FastAPI backend in real-time.

HOW TO USE:
1. Open Omniverse Kit App (kgptwin26.kit.bat --portable)
2. Window > Script Editor
3. Paste this entire script
4. Click Execute (Play button)
5. Watch the sun animate and thermal data flow to the backend

REQUIREMENTS:
- Omniverse Kit app running with a stage open
- FastAPI backend running on localhost:8000
"""

import carb
import omni.usd
import json
import math
import time
import datetime
import threading
import urllib.request
from pxr import UsdGeom, UsdLux, Gf, Sdf

# =============================================================================
# Configuration
# =============================================================================

BACKEND_URL = "http://localhost:8000/ingest"
HOURS_TO_SIMULATE = 24
SECONDS_PER_HOUR = 5          # Real seconds per simulated hour (5s = fast demo)
BUILDING_SOLAR_EFFICIENCY = 0.7  # How much solar energy the roof absorbs
ROOF_AREA_M2 = {
    "Building_A": 450.0,    # Ladies Hostel 1 - larger roof
    "Building_B": 380.0,    # Ladies Hostel 2
    "TechHall":  800.0,     # Technology Hall - biggest building
}

# Solar constant (W/m^2) at earth surface on a clear day
SOLAR_CONSTANT = 1000.0

# =============================================================================
# Sun Setup
# =============================================================================

def get_or_create_sun(stage):
    """Find or create a DistantLight (Sun) in the stage."""
    sun_path = Sdf.Path("/World/Sun")

    sun_prim = stage.GetPrimAtPath(sun_path)
    if not sun_prim.IsValid():
        sun_prim = stage.DefinePrim(sun_path, "DistantLight")
        carb.log_info("[KGP-Twin] Created DistantLight at /World/Sun")

    sun = UsdLux.DistantLight(sun_prim)

    # Set initial properties
    sun.GetIntensityAttr().Set(50000.0)
    sun.GetDisplayColorAttr().Set([(1.0, 0.95, 0.8)])

    # Add xform ops for rotation
    xformable = UsdGeom.Xformable(sun_prim)
    rotate_op = xformable.AddRotateXYZOp()
    rotate_op.Set(Gf.Vec3d(0, 0, 0))

    return sun, xformable, rotate_op


def create_building_prims(stage):
    """Create or find building prims and their thermal display materials."""
    buildings = {}

    for bldg_id, roof_area in ROOF_AREA_M2.items():
        path = Sdf.Path(f"/World/{bldg_id}")

        prim = stage.GetPrimAtPath(path)
        if not prim.IsValid():
            prim = stage.DefinePrim(path, "Cube")
            prim.GetAttribute("size").Set(10.0)

            xformable = UsdGeom.Xformable(prim)
            # Position buildings on the ground plane
            positions = {
                "Building_A": Gf.Vec3d(-200, 5, 100),
                "Building_B": Gf.Vec3d(50, 7, 150),
                "TechHall":  Gf.Vec3d(0, 10, -100),
            }
            pos = positions.get(bldg_id, Gf.Vec3d(0, 5, 0))
            xformable.AddTranslateOp().Set(pos)

            # Scale to building proportions
            scales = {
                "Building_A": Gf.Vec3d(20, 10, 15),
                "Building_B": Gf.Vec3d(18, 12, 14),
                "TechHall":  Gf.Vec3d(40, 15, 25),
            }
            xformable.AddScaleOp().Set(scales.get(bldg_id, Gf.Vec3d(10, 10, 10)))

            gprim = UsdGeom.Gprim(prim)
            gprim.GetDisplayColorAttr().Set([(0.4, 0.6, 0.4)])
            gprim.GetDisplayOpacityAttr().Set([0.9])

            carb.log_info(f"[KGP-Twin] Created building prim: {bldg_id}")

        buildings[bldg_id] = {
            "prim": prim,
            "roof_area": roof_area,
            "thermal_display": None,
        }

        # Create a flat "thermal overlay" cube on top of each building
        thermal_path = Sdf.Path(f"/World/{bldg_id}/thermal_overlay")
        thermal_prim = stage.GetPrimAtPath(thermal_path)
        if not thermal_prim.IsValid():
            thermal_prim = stage.DefinePrim(thermal_path, "Cube")
            thermal_prim.GetAttribute("size").Set(1.0)

            tx = UsdGeom.Xformable(thermal_prim)
            tx.AddTranslateOp().Set(Gf.Vec3d(0, 1.2, 0))
            tx.AddScaleOp().Set(Gf.Vec3d(1, 0.1, 1))

            gprim = UsdGeom.Gprim(thermal_prim)
            gprim.GetDisplayColorAttr().Set([(0.0, 0.0, 1.0)])
            gprim.GetDisplayOpacityAttr().Set([0.6])

        buildings[bldg_id]["thermal_display"] = thermal_prim

    return buildings


# =============================================================================
# Thermal Calculation
# =============================================================================

def calculate_thermal_load(sun_angle_deg, roof_area):
    """
    Calculate thermal load (BTU/hr) based on sun angle and roof area.

    When sun is directly overhead (angle=90), maximum solar flux hits the roof.
    At grazing angles (0 or 180), minimal flux.
    """
    angle_rad = math.radians(sun_angle_deg)

    # Solar incidence factor: peaks at 90 degrees (noon)
    # sin(angle) gives 0 at horizon, 1 at zenith
    incidence = max(0, math.sin(angle_rad))

    # Only during "daylight" hours (sun above horizon)
    if sun_angle_deg < 0 or sun_angle_deg > 180:
        incidence = 0.0

    # Solar power hitting the roof (Watts)
    solar_power_w = SOLAR_CONSTANT * incidence * BUILDING_SOLAR_EFFICIENCY * (roof_area / 100.0)

    # Convert to BTU/hr (1 W = 3.412 BTU/hr)
    btu_hr = solar_power_w * 3.412

    return round(btu_hr, 2), round(incidence * 100, 1)


def get_thermal_color(btu, max_btu):
    """Map BTU value to a color: blue (cold) -> green -> yellow -> red (hot)."""
    if max_btu <= 0:
        return (0.0, 0.0, 1.0)

    t = min(1.0, btu / max_btu)

    if t < 0.25:
        r, g, b = 0.0, t * 4, 1.0
    elif t < 0.5:
        r, g, b = 0.0, 1.0, 1.0 - (t - 0.25) * 4
    elif t < 0.75:
        r, g, b = (t - 0.5) * 4, 1.0, 0.0
    else:
        r, g, b = 1.0, 1.0 - (t - 0.75) * 4, 0.0

    return (round(r, 2), round(g, 2), round(b, 2))


# =============================================================================
# Backend Communication
# =============================================================================

def post_thermal_data(sensor_id, btu_value, hour):
    """Send thermal reading to FastAPI backend."""
    payload = {
        "sensor_id": sensor_id,
        "type": "thermal",
        "value": btu_value,
        "prediction": {
            "building_id": sensor_id.replace("thermal_sensor_", ""),
            "thermal_load_btu": btu_value,
            "simulated_hour": hour,
            "solar_incidence_pct": 0
        },
        "timestamp": datetime.datetime.now().isoformat()
    }

    try:
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            BACKEND_URL,
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST"
        )
        urllib.request.urlopen(req, timeout=3)
        return True
    except Exception as e:
        carb.log_warn(f"[KGP-Twin] POST failed: {e}")
        return False


# =============================================================================
# Main Simulation Loop
# =============================================================================

def run_simulation():
    """Main simulation: animate sun, calculate thermal load, post to backend."""
    usd_context = omni.usd.get_context()
    if usd_context is None:
        carb.log_error("[KGP-Twin] No USD context. Open or create a stage first.")
        return

    stage = usd_context.get_stage()
    if not stage:
        carb.log_error("[KGP-Twin] No stage. Go to File > New Stage first.")
        return

    carb.log_info("=" * 60)
    carb.log_info("[KGP-Twin] THERMAL & SOLAR SIMULATION STARTING")
    carb.log_info("=" * 60)

    # Setup
    sun, sun_xform, sun_rotate = get_or_create_sun(stage)
    buildings = create_building_prims(stage)

    carb.log_info(f"[KGP-Twin] Sun: /World/Sun")
    carb.log_info(f"[KGP-Twin] Buildings: {list(buildings.keys())}")
    carb.log_info(f"[KGP-Twin] Speed: {SECONDS_PER_HOUR}s per simulated hour")
    carb.log_info(f"[KGP-Twin] Backend: {BACKEND_URL}")
    carb.log_info("")

    # Simulation loop
    for hour in range(HOURS_TO_SIMULATE):
        # Sun angle: 0 at sunrise (6am), 90 at noon (12pm), 180 at sunset (6pm)
        # Maps hour 0-24 to angle 0-360
        sun_angle = (hour / 24.0) * 360.0

        # Rotate the sun
        sun_rotate.Set(Gf.Vec3d(0, sun_angle, 0))

        # Adjust sun intensity based on time of day
        if 6 <= hour <= 18:
            # Daytime: intensity peaks at noon
            noon_factor = 1.0 - abs(hour - 12) / 6.0
            sun.GetIntensityAttr().Set(30000 + 40000 * noon_factor)
        else:
            # Nighttime
            sun.GetIntensityAttr().Set(0)

        carb.log_info(f"[KGP-Twin] HOUR {hour:02d}:00 | Sun angle: {sun_angle:.0f} deg")

        # Calculate thermal for each building
        max_btu = 0
        thermal_data = {}

        for bldg_id, bldg in buildings.items():
            btu, incidence_pct = calculate_thermal_load(sun_angle, bldg["roof_area"])
            thermal_data[bldg_id] = (btu, incidence_pct)
            max_btu = max(max_btu, btu)

        # Update visualizations and post data
        for bldg_id, (btu, incidence_pct) in thermal_data.items():
            # Update thermal overlay color
            thermal_prim = buildings[bldg_id]["thermal_display"]
            if thermal_prim and thermal_prim.IsValid():
                color = get_thermal_color(btu, max(max_btu, 1))
                UsdGeom.Gprim(thermal_prim).GetDisplayColorAttr().Set([color])

                # Scale overlay based on intensity
                tx = UsdGeom.Xformable(thermal_prim)
                scale = 0.1 + 0.9 * (incidence_pct / 100.0)
                # Get existing scale op and update
                for op in tx.GetOrderedXformOps():
                    if op.GetOpName() == "xformOp:scale":
                        op.Set(Gf.Vec3d(scale, 0.1, scale))
                        break

            carb.log_info(f"  {bldg_id}: {btu:.0f} BTU/hr | Solar incidence: {incidence_pct:.0f}% | Roof: {buildings[bldg_id]['roof_area']}m2")

            # Post to backend
            sensor_id = f"thermal_sensor_{bldg_id}"
            post_thermal_data(sensor_id, btu, hour)

        carb.log_info("")

        # Wait for next simulated hour
        time.sleep(SECONDS_PER_HOUR)

    carb.log_info("=" * 60)
    carb.log_info("[KGP-Twin] THERMAL & SOLAR SIMULATION COMPLETE")
    carb.log_info("=" * 60)


# =============================================================================
# Entry Point - Run in background thread to not freeze UI
# =============================================================================

thread = threading.Thread(target=run_simulation, daemon=True)
thread.start()

print("[KGP-Twin] Thermal simulation started in background thread")
print("[KGP-Twin] Watch the Carb console for hourly BTU readings")

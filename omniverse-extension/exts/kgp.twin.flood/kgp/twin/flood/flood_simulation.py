"""
Flood Simulation Manager for KGP-Twin Extension
Creates USD-based water visualization with physics collision for flood alerts.
"""

import carb
import random

try:
    import omni.usd
except ImportError:
    carb.log_warn("[KGP-Twin] omni.usd not available")
    omni.usd = None


class FloodSimulationManager:
    """Manages USD-based flood simulations with physics."""

    BUILDING_POSITIONS = {
        "Building_A": {"x": -200, "y": 100, "z": 0, "name": "Ladies Hostel 1"},
        "Building_B": {"x": 50, "y": 150, "z": 0, "name": "Ladies Hostel 2"},
        "Building_C": {"x": 0, "y": -100, "z": 0, "name": "Technology Hall"},
        "TechHall": {"x": 0, "y": -100, "z": 0, "name": "Technology Hall"},
        "Hall_6": {"x": -100, "y": -50, "z": 0, "name": "Hall 6"},
        "Campus": {"x": 0, "y": 0, "z": 0, "name": "Main Campus"},
    }

    def __init__(self):
        self.active_simulations = {}

    def spawn_flood(
        self,
        building_id: str,
        depth: float = 1.0,
        particle_count: int = 5000,
        flow_rate: float = 10.0,
        gravity: float = -9.81
    ):
        if omni.usd is None:
            carb.log_error("[KGP-Twin] Cannot spawn flood - omni.usd not available")
            return

        usd_context = omni.usd.get_context()
        if usd_context is None:
            carb.log_error("[KGP-Twin] No USD context available")
            return

        stage = usd_context.get_stage()
        if not stage:
            carb.log_error("[KGP-Twin] No USD stage - go to File > New Stage")
            return

        carb.log_info(f"[KGP-Twin] Spawning flood at {building_id}: depth={depth}m")

        position = self.BUILDING_POSITIONS.get(building_id, {"x": 0, "y": 0, "z": 0})
        flood_path = f"/World/KGP_Floods/{building_id}_flood"

        self._cleanup_building(building_id)

        try:
            self._create_water_volume(stage, flood_path, position, depth, flow_rate)
            self.active_simulations[building_id] = {
                "path": flood_path,
                "depth": depth,
                "particles": particle_count
            }
            carb.log_info(f"[KGP-Twin] Flood visualization created at {flood_path}")
        except Exception as e:
            carb.log_error(f"[KGP-Twin] Failed to create flood: {e}")

    def _create_water_volume(self, stage, path, position, depth, flow_rate):
        from pxr import UsdGeom, Sdf, Gf

        water_size = max(10.0, depth * 5)
        water_height = max(0.5, depth)

        # Create main water cube
        water_path = Sdf.Path(f"{path}/water")
        water_prim = stage.DefinePrim(water_path, "Cube")
        water_prim.GetAttribute("size").Set(water_size)

        xformable = UsdGeom.Xformable(water_prim)
        xformable.AddTranslateOp().Set(
            Gf.Vec3d(position["x"], position["y"], position["z"] + water_height / 2)
        )
        xformable.AddScaleOp().Set((1, 1, water_height / water_size))

        gprim = UsdGeom.Gprim(water_prim)
        gprim.GetDisplayColorAttr().Set([(0.1, 0.4, 0.9)])
        gprim.GetDisplayOpacityAttr().Set([0.5])

        # Add physics collision
        try:
            from pxr import UsdPhysics
            UsdPhysics.CollisionAPI.Apply(water_prim)
            carb.log_info("[KGP-Twin] Physics collision applied to water volume")
        except Exception as e:
            carb.log_warn(f"[KGP-Twin] Could not apply physics collision: {e}")

        # Create ground plane
        ground_path = Sdf.Path(f"{path}/ground")
        if not stage.GetPrimAtPath(ground_path).IsValid():
            ground_prim = stage.DefinePrim(ground_path, "Cube")
            ground_prim.GetAttribute("size").Set(water_size * 2)
            gxform = UsdGeom.Xformable(ground_prim)
            gxform.AddTranslateOp().Set(
                Gf.Vec3d(position["x"], position["y"], -0.1)
            )
            gxform.AddScaleOp().Set((1, 1, 0.02))
            UsdGeom.Gprim(ground_prim).GetDisplayColorAttr().Set([(0.3, 0.3, 0.2)])

            # Add collision to ground too
            try:
                from pxr import UsdPhysics
                UsdPhysics.CollisionAPI.Apply(ground_prim)
            except Exception:
                pass

    def _cleanup_building(self, building_id):
        if building_id in self.active_simulations:
            path = self.active_simulations[building_id]["path"]
            self._remove_prim(path)
            del self.active_simulations[building_id]
            carb.log_info(f"[KGP-Twin] Cleaned up simulation for {building_id}")

    def _remove_prim(self, path):
        if not path:
            return
        try:
            usd_context = omni.usd.get_context()
            if usd_context:
                stage = usd_context.get_stage()
                if stage:
                    stage.RemovePrim(path)
        except Exception as e:
            carb.log_warn(f"[KGP-Twin] Could not remove prim: {e}")

    def cleanup(self):
        building_ids = list(self.active_simulations.keys())
        for building_id in building_ids:
            self._cleanup_building(building_id)
        carb.log_info("[KGP-Twin] All simulations cleaned up")

    def get_status(self):
        return {
            "active_count": len(self.active_simulations),
            "simulations": {
                bid: {"depth": info["depth"], "particles": info["particles"]}
                for bid, info in self.active_simulations.items()
            }
        }

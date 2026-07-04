"""
KGP-Twin WebSocket Bridge for Omniverse Script Editor
Paste this into USD Composer's Script Editor to connect to FastAPI backend.

Prerequisites:
1. FastAPI backend running: uvicorn main:app --reload
2. USD Composer (Kit App Template) open

Usage:
1. Open USD Composer
2. Window > Script Editor
3. Paste this code
4. Click Execute
"""

import carb
import omni.usd
import json
import threading
import time

try:
    import websocket
except ImportError:
    carb.log_warn("[KGP-Twin] Installing websocket-client...")
    import omni.kit.pipapi
    omni.kit.pipapi.install("websocket-client")
    import websocket


class KgpTwinBridge:
    """WebSocket bridge connecting FastAPI to Omniverse."""
    
    def __init__(self, url="ws://localhost:8000/ws/alerts"):
        self.url = url
        self.ws = None
        self.thread = None
        self.running = False
        self.connected = False
        
        # Building positions in USD coordinates
        self.building_positions = {
            "Building_A": {"x": -200, "y": 100, "z": 0},
            "Building_B": {"x": 50, "y": 150, "z": 0},
            "Building_C": {"x": 0, "y": -100, "z": 0},
            "TechHall": {"x": 0, "y": -100, "z": 0},
            "Hall_6": {"x": 100, "y": 50, "z": 0},
        }
    
    def start(self):
        """Start the WebSocket listener in a background thread."""
        if self.running:
            carb.log_warn("[KGP-Twin] Already running")
            return
        
        self.running = True
        self.thread = threading.Thread(target=self._run_loop, daemon=True)
        self.thread.start()
        carb.log_info("[KGP-Twin] Bridge started - listening for alerts")
    
    def stop(self):
        """Stop the WebSocket listener."""
        self.running = False
        if self.ws:
            try:
                self.ws.close()
            except:
                pass
        carb.log_info("[KGP-Twin] Bridge stopped")
    
    def _run_loop(self):
        """Main WebSocket loop with auto-reconnect."""
        while self.running:
            try:
                carb.log_info(f"[KGP-Twin] Connecting to {self.url}...")
                self.ws = websocket.WebSocketApp(
                    self.url,
                    on_open=self._on_open,
                    on_message=self._on_message,
                    on_error=self._on_error,
                    on_close=self._on_close
                )
                self.ws.run_forever()
            except Exception as e:
                carb.log_error(f"[KGP-Twin] Connection error: {e}")
            
            if self.running:
                carb.log_info("[KGP-Twin] Reconnecting in 3 seconds...")
                time.sleep(3)
    
    def _on_open(self, ws):
        """Handle successful connection."""
        self.connected = True
        carb.log_info("[KGP-Twin] Connected to FastAPI backend!")
    
    def _on_message(self, ws, message):
        """Handle incoming alert message."""
        try:
            data = json.loads(message)
            msg_type = data.get("type", "unknown")
            
            carb.log_info(f"[KGP-Twin] Received alert: {msg_type}")
            
            if msg_type == "flood":
                self._handle_flood(data)
            elif msg_type == "energy_anomaly":
                self._handle_energy_anomaly(data)
            else:
                carb.log_info(f"[KGP-Twin] Unknown alert type: {msg_type}")
                
        except json.JSONDecodeError as e:
            carb.log_error(f"[KGP-Twin] Failed to parse message: {e}")
    
    def _on_error(self, ws, error):
        """Handle WebSocket error."""
        carb.log_error(f"[KGP-Twin] WebSocket error: {error}")
        self.connected = False
    
    def _on_close(self, ws, close_code, close_msg):
        """Handle connection closed."""
        self.connected = False
        carb.log_info(f"[KGP-Twin] Connection closed: {close_code}")
    
    def _handle_flood(self, data):
        """Handle flood alert - create water particles."""
        building_id = data.get("building_id", "Building_C")
        depth = data.get("depth", 1.0)
        risk = data.get("risk", 0.0)
        
        carb.log_warn(f"FLOOD ALERT: {building_id} | Depth: {depth}m | Risk: {risk}")
        
        # Get position for this building
        pos = self.building_positions.get(building_id, {"x": 0, "y": 0, "z": 0})
        
        # Create flood visualization in USD
        self._create_flood_prims(building_id, pos, depth)
    
    def _handle_energy_anomaly(self, data):
        """Handle energy anomaly alert."""
        building_id = data.get("building_id", "unknown")
        value = data.get("value", 0)
        
        carb.log_warn(f"ENERGY ANOMALY: {building_id} | Value: {value}")
    
    def _create_flood_prims(self, building_id, position, depth):
        """Create USD prims to visualize the flood."""
        try:
            stage = omni.usd.get_context().get_stage()
            if not stage:
                carb.log_error("[KGP-Twin] No USD stage available")
                return
            
            # Create flood container
            flood_path = f"/World/KGP_Floods/{building_id}_flood"
            
            # Remove existing flood if any
            existing = stage.GetPrimAtPath(flood_path)
            if existing.IsValid():
                stage.RemovePrim(flood_path)
            
            # Create water cube (simplified particle visualization)
            from pxr import UsdGeom, Gf
            
            cube_prim = stage.DefinePrim(flood_path, "Cube")
            cube_prim.GetAttribute("size").Set(depth * 5)
            
            # Position it at the building
            xform = UsdGeom.Xformable(cube_prim)
            xform.AddTranslateOp().Set((
                position["x"],
                position["y"],
                position["z"] + depth
            ))
            
            # Make it blue and semi-transparent
            UsdGeom.Gprim(cube_prim).GetDisplayColorAttr().Set([(0.2, 0.5, 1.0)])
            UsdGeom.Gprim(cube_prim).GetDisplayOpacityAttr().Set([0.4])
            
            carb.log_info(f"[KGP-Twin] Flood visualization created at {flood_path}")
            
            # Add label
            label_path = f"{flood_path}_label"
            label_prim = stage.DefinePrim(label_path, "Scope")
            
            # Animate the flood rising (simplified)
            self._animate_flood_rise(cube_prim, depth)
            
        except Exception as e:
            carb.log_error(f"[KGP-Twin] Failed to create flood prims: {e}")
    
    def _animate_flood_rise(self, prim, target_depth):
        """Animate the flood cube rising."""
        try:
            from pxr import UsdGeom, Gf
            
            xform = UsdGeom.Xformable(prim)
            
            # Get current translate
            translate_ops = xform.GetTranslateOps()
            if translate_ops:
                current = translate_ops[0].Get()
                # Animate to target height
                target_z = current[2] + target_depth
                
                carb.log_info(f"[KGP-Twin] Animating flood rise to {target_z:.1f}m")
            
        except Exception as e:
            carb.log_error(f"[KGP-Twin] Animation error: {e}")


# ============================================================
# EXECUTE THIS CODE TO START THE BRIDGE
# ============================================================

# Create global bridge instance
bridge = KgpTwinBridge()

# Start listening
bridge.start()

print("=" * 60)
print("  KGP-Twin Bridge Started!")
print("  Listening for alerts on ws://localhost:8000/ws/alerts")
print("  Send a flood alert from the simulator to test")
print("=" * 60)

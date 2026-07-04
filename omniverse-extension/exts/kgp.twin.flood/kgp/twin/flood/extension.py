"""
KGP-Twin Flood Simulation Extension
Real-time Digital Twin — syncs with FastAPI backend and React Web UI
via WebSocket broadcasts. Both clients receive identical data simultaneously.
"""

import omni.ext
import omni.ui as ui
import carb

from .websocket_client import WebSocketClient
from .flood_simulation import FloodSimulationManager


class KgpTwinFloodExtension(omni.ext.IExt):

    def on_startup(self, ext_id: str):
        print(f"[KGP-Twin] Extension starting: {ext_id}")

        self._websocket_client = WebSocketClient()
        self._flood_manager = FloodSimulationManager()
        self._window = None

        # Live data state — mirrors what React Web UI shows
        self._live_data = {
            "rain_depth": 0.0,
            "rain_risk": 0.0,
            "energy_a": 148.0,
            "energy_b": 265.0,
            "energy_c": 402.0,
            "last_alert_type": "",
            "last_alert_building": "",
            "last_alert_depth": 0.0,
            "last_alert_risk": 0.0,
        }

        self._websocket_client.on_flood_alert = self._on_flood_alert
        self._websocket_client.on_energy_alert = self._on_energy_alert
        self._websocket_client.on_sensor_data = self._on_sensor_data

        self._create_window()
        self._websocket_client.connect()

        try:
            import omni.kit.app
            app = omni.kit.app.get_app()
            if app:
                self._update_sub = app.get_update_event_stream().create_subscription_to_pop(
                    self._on_update
                )
        except Exception as e:
            carb.log_warn(f"[KGP-Twin] Update sub failed: {e}")

        carb.log_info("[KGP-Twin] Extension started — synced with FastAPI WebSocket")

    def on_shutdown(self):
        self._websocket_client.disconnect()
        self._flood_manager.cleanup()
        if self._window:
            self._window.destroy()
            self._window = None

    def _create_window(self):
        self._window = ui.Window("KGP-Twin Digital Twin", width=380, height=550)

        with self._window.frame:
            with ui.VStack(spacing=4):
                # Header
                ui.Label(
                    "KGP-TWIN DIGITAL TWIN",
                    height=28,
                    style={"font_size": 16, "color": 0xFF00D4FF, "bold": True}
                )

                # Connection status
                with ui.HStack(height=22):
                    ui.Label("Backend:", width=70, style={"font_size": 11})
                    self._status_label = ui.Label("Disconnected", style={"font_size": 11, "color": 0xFFFF3366})

                ui.Separator(height=1)

                # Live Sensor Data Section
                ui.Label("LIVE SENSOR DATA", height=22, style={"font_size": 12, "color": 0xFF00FF88, "bold": True})

                # Flood sensor
                with ui.HStack(height=20):
                    ui.Label("Rainfall:", width=70, style={"font_size": 11})
                    self._rain_val = ui.Label("0 mm/hr", style={"font_size": 11, "color": 0xFF4488FF})

                with ui.HStack(height=20):
                    ui.Label("Flood Risk:", width=70, style={"font_size": 11})
                    self._risk_val = ui.Label("0%", style={"font_size": 11, "color": 0xFF00FF88})

                with ui.HStack(height=20):
                    ui.Label("Depth:", width=70, style={"font_size": 11})
                    self._depth_val = ui.Label("0.00 m", style={"font_size": 11, "color": 0xFF4488FF})

                ui.Separator(height=1)

                # Energy sensors
                ui.Label("ENERGY LOADS", height=22, style={"font_size": 12, "color": 0xFF00FF88, "bold": True})

                with ui.HStack(height=20):
                    ui.Label("Hostel 1:", width=70, style={"font_size": 11})
                    self._energy_a = ui.Label("148 kW", style={"font_size": 11, "color": 0xFF00FF88})

                with ui.HStack(height=20):
                    ui.Label("Hostel 2:", width=70, style={"font_size": 11})
                    self._energy_b = ui.Label("265 kW", style={"font_size": 11, "color": 0xFF00FF88})

                with ui.HStack(height=20):
                    ui.Label("Tech Hall:", width=70, style={"font_size": 11})
                    self._energy_c = ui.Label("402 kW", style={"font_size": 11, "color": 0xFF00FF88})

                ui.Separator(height=1)

                # Last Alert
                ui.Label("LAST ALERT", height=22, style={"font_size": 12, "color": 0xFFFF3366, "bold": True})
                self._alert_label = ui.Label("None", style={"font_size": 11, "color": 0xFFAAAAAA})

                ui.Separator(height=1)

                # Storm Trigger
                ui.Label("MASTER CONTROL", height=22, style={"font_size": 12, "color": 0xFF00FF88, "bold": True})

                self._storm_btn = ui.Button(
                    "TRIGGER STORM",
                    clicked_fn=self._on_storm_trigger,
                    height=35,
                    style={"background_color": 0xFF330066, "color": 0xFFFF3366, "font_size": 13}
                )

                self._storm_status = ui.Label("", style={"font_size": 10, "color": 0xFFFF3366})

                ui.Separator(height=1)

                # Direct Simulation Controls
                ui.Label("SIMULATION CONTROLS", height=22, style={"font_size": 12, "color": 0xFF00FF88, "bold": True})

                with ui.HStack(height=35, spacing=8):
                    ui.Button("Spawn Flood", clicked_fn=self._on_spawn_flood, height=30,
                              style={"background_color": 0xFF003366, "color": 0xFF4488FF, "font_size": 12})
                    ui.Button("Stop All", clicked_fn=self._on_stop_flood, height=30,
                              style={"background_color": 0xFF330000, "color": 0xFFFF3366, "font_size": 12})

                with ui.HStack(height=25):
                    ui.Label("Depth (m):", width=70, style={"font_size": 11})
                    self._depth_input = ui.FloatField(width=80)
                    self._depth_input.model.set_value(1.5)

                with ui.HStack(height=25):
                    ui.Label("Flow Rate:", width=70, style={"font_size": 11})
                    self._flow_input = ui.FloatField(width=80)
                    self._flow_input.model.set_value(10.0)

                ui.Separator(height=1)

                # Event Log
                ui.Label("EVENT LOG", height=22, style={"font_size": 12, "color": 0xFF00FF88, "bold": True})
                with ui.ScrollingFrame(height=120):
                    self._log_area = ui.Label(
                        "Connected to FastAPI backend...\nWaiting for sensor data...",
                        height=110,
                        alignment=ui.Alignment.LEFT_TOP,
                        style={"font_size": 10, "word_wrap": True}
                    )

    def _on_update(self, event):
        try:
            self._websocket_client.process_messages()
        except Exception as e:
            carb.log_warn(f"[KGP-Twin] Update error: {e}")

    def _on_storm_trigger(self):
        """Trigger storm via FastAPI — same endpoint the React Web UI uses."""
        import threading

        def _do_trigger():
            try:
                import urllib.request
                import json
                req = urllib.request.Request(
                    "http://localhost:8000/api/simulate/storm",
                    method="POST",
                    headers={"Content-Type": "application/json"}
                )
                resp = urllib.request.urlopen(req, timeout=5)
                data = json.loads(resp.read())
                carb.log_info(f"[KGP-Twin] Storm triggered: {data}")
            except Exception as e:
                carb.log_error(f"[KGP-Twin] Storm trigger failed: {e}")

        threading.Thread(target=_do_trigger, daemon=True).start()
        self._storm_status.text = "Storm triggered — check Web UI + Omniverse"
        self._log("MASTER CONTROL: Storm simulation triggered")

    def _on_spawn_flood(self):
        """Direct spawn — creates flood in Omniverse only (no API call)."""
        depth = float(self._depth_input.model.get_value_as_float())
        flow_rate = float(self._flow_input.model.get_value_as_float())

        self._flood_manager.spawn_flood(
            building_id="Campus",
            depth=depth,
            flow_rate=flow_rate,
        )
        self._log(f"FLOOD SPAWNED: depth={depth}m flow={flow_rate}")

    def _on_stop_flood(self):
        """Stop all active flood simulations."""
        self._flood_manager.cleanup()
        self._log("All simulations stopped")

    def _on_flood_alert(self, data: dict):
        """Handle flood alert — update live data and spawn 3D water."""
        building_id = data.get("building_id", "Campus")
        depth = data.get("depth", 0.0)
        risk = data.get("risk", 0.0)

        self._live_data["last_alert_type"] = "FLOOD"
        self._live_data["last_alert_building"] = building_id
        self._live_data["last_alert_depth"] = depth
        self._live_data["last_alert_risk"] = risk
        self._live_data["rain_depth"] = depth
        self._live_data["rain_risk"] = risk

        self._log(f"FLOOD: {building_id} | {depth:.2f}m | risk={risk:.0%}")

        # Spawn 3D flood visualization in Omniverse viewport
        self._flood_manager.spawn_flood(
            building_id=building_id,
            depth=depth,
            flow_rate=depth * 5,
        )

    def _on_energy_alert(self, data: dict):
        """Handle energy anomaly alert."""
        building_id = data.get("building_id", "unknown")
        risk = data.get("risk", 0.0)

        self._live_data["last_alert_type"] = "ENERGY ANOMALY"
        self._live_data["last_alert_building"] = building_id
        self._live_data["last_alert_risk"] = risk

        self._log(f"ENERGY ANOMALY: {building_id} | risk={risk:.0%}")

    def _on_sensor_data(self, data: dict):
        """Handle raw sensor reading broadcast."""
        sensor_id = data.get("sensor_id", "")
        value = data.get("value", 0)
        msg_type = data.get("type", "")

        if msg_type == "flood" and "prediction" in data:
            pred = data["prediction"]
            self._live_data["rain_depth"] = value
            self._live_data["rain_risk"] = pred.get("risk_score", 0)

    def _log(self, message: str):
        if self._log_area:
            import datetime
            ts = datetime.datetime.now().strftime("%H:%M:%S")
            self._log_area.text = f"[{ts}] {message}\n" + self._log_area.text

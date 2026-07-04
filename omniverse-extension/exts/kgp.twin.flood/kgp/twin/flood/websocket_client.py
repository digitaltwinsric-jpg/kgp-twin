"""
WebSocket Client for KGP-Twin Extension
Connects to FastAPI backend to receive real-time alerts.
"""

import json
import threading
import queue
import time
import carb

try:
    import websocket
except ImportError:
    carb.log_warn("[KGP-Twin] websocket-client not found")
    websocket = None


class WebSocketClient:

    def __init__(self, url: str = "ws://localhost:8000/ws/alerts"):
        self.url = url
        self.ws = None
        self.thread = None
        self.connected = False
        self.running = False
        self._lock = threading.Lock()

        self.message_queue = queue.Queue()

        self.on_flood_alert = None
        self.on_energy_alert = None
        self.on_sensor_data = None
        self.on_connect = None
        self.on_disconnect = None

    def connect(self):
        with self._lock:
            if self.connected:
                carb.log_warn("[KGP-Twin] Already connected")
                return

            if websocket is None:
                carb.log_error("[KGP-Twin] websocket-client not available")
                return

            self.running = True
            self.thread = threading.Thread(target=self._run, daemon=True)
            self.thread.start()
            carb.log_info(f"[KGP-Twin] Connecting to {self.url}")

    def disconnect(self):
        with self._lock:
            self.running = False
            self.connected = False

        ws = self.ws
        if ws:
            try:
                ws.close()
            except Exception:
                pass
        self.ws = None

    def process_messages(self):
        while not self.message_queue.empty():
            try:
                msg_type, data = self.message_queue.get_nowait()
                if msg_type == "flood" and self.on_flood_alert:
                    self.on_flood_alert(data)
                elif msg_type == "energy_anomaly" and self.on_energy_alert:
                    self.on_energy_alert(data)
                elif msg_type == "sensor_data" and self.on_sensor_data:
                    self.on_sensor_data(data)
            except queue.Empty:
                break

    def _run(self):
        while self.running:
            try:
                ws = websocket.WebSocketApp(
                    self.url,
                    on_open=self._on_open,
                    on_message=self._on_message,
                    on_error=self._on_error,
                    on_close=self._on_close
                )
                self.ws = ws
                ws.run_forever(ping_interval=30, ping_timeout=10)
            except Exception as e:
                carb.log_error(f"[KGP-Twin] WebSocket error: {e}")

            with self._lock:
                was_connected = self.connected
                self.connected = False
                self.ws = None

            if was_connected and self.on_disconnect:
                try:
                    self.on_disconnect()
                except Exception:
                    pass

            if self.running:
                carb.log_info("[KGP-Twin] Reconnecting in 3s...")
                time.sleep(3)

    def _on_open(self, ws):
        with self._lock:
            self.connected = True
        carb.log_info("[KGP-Twin] WebSocket connected")
        if self.on_connect:
            try:
                self.on_connect()
            except Exception:
                pass

    def _on_message(self, ws, message):
        try:
            data = json.loads(message)
            msg_type = data.get("type", "")
            carb.log_info(f"[KGP-Twin] Received: {msg_type}")
            self.message_queue.put((msg_type, data))
        except json.JSONDecodeError as e:
            carb.log_error(f"[KGP-Twin] Failed to parse message: {e}")

    def _on_error(self, ws, error):
        carb.log_warn(f"[KGP-Twin] WebSocket error: {error}")

    def _on_close(self, ws, close_status_code, close_msg):
        with self._lock:
            self.connected = False
            self.ws = None
        carb.log_info(f"[KGP-Twin] WebSocket closed: {close_status_code}")

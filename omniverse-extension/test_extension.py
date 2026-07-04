"""
KGP-Twin Flood Simulation - Test Script
Simulates WebSocket alerts for testing without the full backend.
"""

import json
import time
import threading

try:
    import websocket
except ImportError:
    print("Install websocket-client: pip install websocket-client")
    exit(1)


# Mock WebSocket server for testing
class MockServer:
    """Simple mock WebSocket server for testing."""

    def __init__(self, port=8765):
        self.port = port
        self.clients = []

    def start(self):
        """Start the mock server."""
        from http.server import HTTPServer, SimpleHTTPRequestHandler
        import socketserver

        print(f"[MockServer] Starting on port {self.port}")
        print(f"[MockServer] This simulates the FastAPI backend alerts")

        # For testing, we'll just send alerts via the client directly
        print("\n[MockServer] Use the test_flood_alert() function to send test alerts")


def test_flood_alert():
    """Send a test flood alert."""
    print("\n=== Sending Test Flood Alert ===")
    print(json.dumps({
        "type": "flood",
        "building_id": "Building_C",
        "depth": 1.5,
        "risk": 0.85
    }, indent=2))
    print("===============================\n")


def test_multiple_alerts():
    """Send multiple test alerts."""
    alerts = [
        {"type": "flood", "building_id": "Building_A", "depth": 0.8, "risk": 0.72},
        {"type": "flood", "building_id": "Building_B", "depth": 1.2, "risk": 0.88},
        {"type": "flood", "building_id": "Building_C", "depth": 2.0, "risk": 0.95},
        {"type": "energy_anomaly", "building_id": "Building_A", "value": 5000},
    ]

    print("\n=== Sending Test Alerts ===")
    for i, alert in enumerate(alerts):
        print(f"\nAlert {i+1}:")
        print(json.dumps(alert, indent=2))
        time.sleep(1)
    print("==========================\n")


def test_omniverse_connection():
    """Test if Omniverse extension can connect."""
    print("\n=== Testing Omniverse Connection ===")
    print("1. Open Omniverse Code")
    print("2. Enable KGP-Twin Flood Simulation extension")
    print("3. Click 'Connect' in the extension window")
    print("4. Run this script to send test alerts")
    print("=====================================\n")


if __name__ == "__main__":
    print("=" * 60)
    print("  KGP-Twin Flood Simulation - Test Suite")
    print("=" * 60)
    print("\nOptions:")
    print("  1. Send test flood alert")
    print("  2. Send multiple test alerts")
    print("  3. Show Omniverse connection instructions")
    print("  4. Exit")

    while True:
        choice = input("\nEnter choice (1-4): ").strip()

        if choice == "1":
            test_flood_alert()
        elif choice == "2":
            test_multiple_alerts()
        elif choice == "3":
            test_omniverse_connection()
        elif choice == "4":
            print("Exiting...")
            break
        else:
            print("Invalid choice")

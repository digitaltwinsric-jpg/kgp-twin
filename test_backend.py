"""
KGP-Twin Backend Test Script
Demonstrates all endpoints and verifies functionality.

Usage: python test_backend.py
Prerequisites: Start server with uvicorn main:app --reload
"""

import requests
import json
import time
import websocket
import threading

BASE_URL = "http://localhost:8000"
WS_URL = "ws://localhost:8000/ws/alerts"

# Track received WebSocket alerts
received_alerts = []


def test_root():
    """Test root endpoint."""
    print("\n[1] Testing GET /")
    resp = requests.get(f"{BASE_URL}/")
    print(f"    Status: {resp.status_code}")
    print(f"    Response: {json.dumps(resp.json(), indent=2)}")
    assert resp.status_code == 200
    return True


def test_ingest_normal():
    """Test ingesting a normal reading (no alert)."""
    print("\n[2] Testing POST /ingest (normal reading)")
    payload = {
        "sensor_id": "sensor_hall6_01",
        "type": "flood",
        "value": 0.25,
        "prediction": {
            "risk_score": 0.3,
            "depth": 0.15,
            "building_id": "Hall_6"
        }
    }
    resp = requests.post(f"{BASE_URL}/ingest", json=payload)
    print(f"    Status: {resp.status_code}")
    print(f"    Response: {json.dumps(resp.json(), indent=2)}")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ingested"
    return True


def test_ingest_flood_alert():
    """Test ingesting a flood reading that triggers an alert."""
    print("\n[3] Testing POST /ingest (flood alert triggered)")
    payload = {
        "sensor_id": "sensor_hall6_02",
        "type": "flood",
        "value": 0.85,
        "prediction": {
            "risk_score": 0.85,
            "depth": 0.72,
            "building_id": "Hall_6"
        }
    }
    resp = requests.post(f"{BASE_URL}/ingest", json=payload)
    print(f"    Status: {resp.status_code}")
    print(f"    Response: {json.dumps(resp.json(), indent=2)}")
    assert resp.status_code == 200
    return True


def test_ingest_energy_alert():
    """Test ingesting an energy reading that triggers an anomaly alert."""
    print("\n[4] Testing POST /ingest (energy anomaly alert)")
    payload = {
        "sensor_id": "sensor_building_a_01",
        "type": "energy",
        "value": 520.5,
        "prediction": {
            "is_anomaly": True,
            "anomaly_score": 0.92,
            "building_id": "Building_A"
        }
    }
    resp = requests.post(f"{BASE_URL}/ingest", json=payload)
    print(f"    Status: {resp.status_code}")
    print(f"    Response: {json.dumps(resp.json(), indent=2)}")
    assert resp.status_code == 200
    return True


def test_get_alerts():
    """Test retrieving alerts."""
    print("\n[5] Testing GET /alerts")
    resp = requests.get(f"{BASE_URL}/alerts")
    print(f"    Status: {resp.status_code}")
    alerts = resp.json()
    print(f"    Alerts found: {len(alerts)}")
    for alert in alerts[:3]:
        print(f"      - {alert['type']}: {alert['building_id']} (risk={alert.get('risk')})")
    assert resp.status_code == 200
    return True


def test_get_readings():
    """Test retrieving readings."""
    print("\n[6] Testing GET /readings")
    resp = requests.get(f"{BASE_URL}/readings")
    print(f"    Status: {resp.status_code}")
    readings = resp.json()
    print(f"    Readings found: {len(readings)}")
    assert resp.status_code == 200
    return True


def test_audit_chain():
    """Test Merkle audit chain verification."""
    print("\n[7] Testing GET /audit/verify")
    resp = requests.get(f"{BASE_URL}/audit/verify")
    print(f"    Status: {resp.status_code}")
    result = resp.json()
    print(f"    Valid: {result['valid']}")
    print(f"    Entries checked: {result['entries_checked']}")
    if result.get("error"):
        print(f"    Error: {result['error']}")
    assert resp.status_code == 200
    assert result["valid"] == True
    return True


def test_get_audit_entries():
    """Test retrieving audit entries."""
    print("\n[8] Testing GET /audit")
    resp = requests.get(f"{BASE_URL}/audit")
    print(f"    Status: {resp.status_code}")
    entries = resp.json()
    print(f"    Audit entries: {len(entries)}")
    if entries:
        print(f"    Latest hash: {entries[0]['entry_hash'][:16]}...")
    assert resp.status_code == 200
    return True


def test_websocket():
    """Test WebSocket connection and alert broadcasting."""
    print("\n[9] Testing WebSocket /ws/alerts")
    
    # Clear previous alerts
    received_alerts.clear()
    
    connected_event = threading.Event()
    message_received = threading.Event()

    def on_message(ws, message):
        data = json.loads(message)
        received_alerts.append(data)
        print(f"    WS Received: {json.dumps(data)}")
        message_received.set()

    def on_open(ws):
        print("    WS Connected, waiting 1s before sending...")
        connected_event.set()

    def on_error(ws, error):
        print(f"    WS Error: {error}")

    def on_close(ws, close_status_code, close_msg):
        print(f"    WS Closed: {close_status_code}")

    ws = websocket.WebSocketApp(
        WS_URL,
        on_open=on_open,
        on_message=on_message,
        on_error=on_error,
        on_close=on_close
    )

    ws_thread = threading.Thread(target=ws.run_forever)
    ws_thread.daemon = True
    ws_thread.start()

    # Wait for connection
    connected_event.wait(timeout=5)
    time.sleep(1)  # Extra delay to ensure connection is fully established

    # Send a flood alert via REST to trigger broadcast
    print("    Sending flood alert to trigger broadcast...")
    payload = {
        "sensor_id": "sensor_hall6_03",
        "type": "flood",
        "value": 0.95,
        "prediction": {
            "risk_score": 0.95,
            "depth": 1.2,
            "building_id": "Hall_6"
        }
    }
    resp = requests.post(f"{BASE_URL}/ingest", json=payload)
    print(f"    POST status: {resp.status_code}")

    # Wait for message with timeout
    message_received.wait(timeout=5)
    
    time.sleep(0.5)  # Small buffer
    ws.close()

    print(f"    Alerts received via WebSocket: {len(received_alerts)}")
    return len(received_alerts) > 0


def main():
    print("=" * 60)
    print("  KGP-Twin Backend Test Suite")
    print("=" * 60)

    tests = [
        ("Root Endpoint", test_root),
        ("Ingest Normal", test_ingest_normal),
        ("Ingest Flood Alert", test_ingest_flood_alert),
        ("Ingest Energy Alert", test_ingest_energy_alert),
        ("Get Alerts", test_get_alerts),
        ("Get Readings", test_get_readings),
        ("Audit Verify", test_audit_chain),
        ("Get Audit Entries", test_get_audit_entries),
        ("WebSocket Alerts", test_websocket),
    ]

    results = []
    for name, test_fn in tests:
        try:
            passed = test_fn()
            results.append((name, passed))
        except Exception as e:
            print(f"    FAILED: {e}")
            results.append((name, False))

    print("\n" + "=" * 60)
    print("  TEST RESULTS")
    print("=" * 60)
    all_passed = True
    for name, passed in results:
        status = "PASS" if passed else "FAIL"
        print(f"  {status}: {name}")
        if not passed:
            all_passed = False

    print("=" * 60)
    if all_passed:
        print("  ALL TESTS PASSED")
    else:
        print("  SOME TESTS FAILED")
    print("=" * 60)


if __name__ == "__main__":
    main()

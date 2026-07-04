"""
KGP-Twin Data Simulator ("The Engine")
Generates synthetic sensor data, runs AI models, and pushes to FastAPI backend.

Usage: python simulator.py
Backend: http://localhost:8000
"""

import os
import sys
import time
import json
import random
import signal
import threading
from datetime import datetime

import joblib
import requests
import numpy as np

# =============================================================================
# Configuration
# =============================================================================

BACKEND_URL = "http://localhost:8000/ingest"
INTERVAL_SECONDS = 3
STORM_DELAY_SECONDS = 30

# Sensor definitions
SENSORS = {
    "rain_gauge_01": {
        "type": "flood",
        "building_id": "Campus",
        "base_value": 50,
        "unit": "mm/hr"
    },
    "smart_meter_A": {
        "type": "energy",
        "building_id": "Building_A",
        "base_value": 150,
        "unit": "kW"
    },
    "smart_meter_B": {
        "type": "energy",
        "building_id": "Building_B",
        "base_value": 280,
        "unit": "kW"
    },
    "smart_meter_C": {
        "type": "energy",
        "building_id": "Building_C",
        "base_value": 420,
        "unit": "kW"
    },
    "air_quality_01": {
        "type": "environmental",
        "building_id": "Campus",
        "base_value": 42,
        "unit": "AQI"
    }
}

# =============================================================================
# State
# =============================================================================

running = True
storm_active = False
storm_intensity = 0
anomaly_active = False
anomaly_counter = 0

# =============================================================================
# Model Loading
# =============================================================================

def load_models():
    """Load the trained ML models."""
    models = {}
    
    energy_path = "energy_model.joblib"
    flood_path = "flood_model.joblib"
    
    if os.path.exists(energy_path):
        models["energy"] = joblib.load(energy_path)
        print(f"[OK] Loaded energy model from {energy_path}")
    else:
        print(f"[WARN] Energy model not found at {energy_path}")
    
    if os.path.exists(flood_path):
        models["flood"] = joblib.load(flood_path)
        print(f"[OK] Loaded flood model from {flood_path}")
    else:
        print(f"[WARN] Flood model not found at {flood_path}")
    
    return models


# =============================================================================
# Model Predictions
# =============================================================================

def predict_flood(models, rain_intensity, duration_hr=1.0, moisture=0.5):
    """Run flood model to predict depth and risk score."""
    if "flood" not in models:
        return {"risk_score": 0.0, "depth": 0.0}
    
    try:
        slope = random.uniform(2.0, 8.0)
        impervious = 0.7
        
        features = np.array([[
            duration_hr,
            rain_intensity,
            moisture,
            slope,
            impervious
        ]])
        
        depth = float(models["flood"].predict(features)[0])
        depth = max(0.0, min(depth, 3.0))
        
        risk_score = min(1.0, depth / 1.5)
        
        return {
            "risk_score": round(risk_score, 4),
            "depth": round(depth, 4),
            "building_id": "Campus"
        }
    except Exception as e:
        print(f"[ERROR] Flood prediction failed: {e}")
        return {"risk_score": 0.0, "depth": 0.0, "building_id": "Campus"}


def predict_energy(models, building_id, hour, temp=20.0):
    """Run energy model to predict load and check for anomalies."""
    if "energy" not in models:
        return {"predicted_load": 0.0, "is_anomaly": False}
    
    try:
        building_map = {"Building_A": 0, "Building_B": 1, "Building_C": 2}
        building_id_num = building_map.get(building_id, 0)
        
        occupancy = 0.15 if hour < 8 or hour > 18 else 0.7
        current_load = SENSORS.get(f"smart_meter_{building_id[-1]}", {}).get("base_value", 200)
        
        features = np.array([[
            building_id_num,
            hour,
            datetime.now().weekday(),
            temp,
            occupancy,
            current_load,
            current_load * 0.95,
            current_load * 0.90,
            current_load * 0.85,
            current_load * 0.80,
            current_load,
            current_load * 0.1
        ]])
        
        predicted = float(models["energy"].predict(features)[0])
        
        is_anomaly = False
        if predicted > 1000 or (hour >= 22 or hour <= 5) and predicted > 800:
            is_anomaly = True
        
        return {
            "predicted_load": round(predicted, 2),
            "is_anomaly": is_anomaly,
            "anomaly_score": round(predicted / 1000.0, 4) if is_anomaly else 0.0,
            "building_id": building_id
        }
    except Exception as e:
        print(f"[ERROR] Energy prediction failed: {e}")
        return {"predicted_load": 0.0, "is_anomaly": False, "building_id": building_id}


# =============================================================================
# Data Generation
# =============================================================================

def generate_rain_data(models, storm_active, storm_intensity):
    """Generate rain gauge reading with optional storm mode."""
    if storm_active:
        intensity = storm_intensity + random.uniform(-20, 20)
        duration = random.uniform(2.0, 6.0)
        moisture = 0.7 + random.uniform(0, 0.3)
    else:
        intensity = random.uniform(0, 80)
        duration = random.uniform(1.0, 4.0)
        moisture = random.uniform(0.2, 0.5)
    
    intensity = max(0, intensity)
    
    prediction = predict_flood(models, intensity, duration, moisture)
    
    return {
        "sensor_id": "rain_gauge_01",
        "type": "flood",
        "value": round(intensity, 2),
        "prediction": prediction,
        "timestamp": datetime.now().isoformat()
    }


def generate_energy_data(models, sensor_id, building_id, anomaly_active):
    """Generate smart meter reading with optional anomaly."""
    now = datetime.now()
    hour = now.hour
    
    base = SENSORS[sensor_id]["base_value"]
    
    if 8 <= hour <= 18 and now.weekday() < 5:
        occupancy_factor = 0.8 + 0.2 * np.sin((hour - 8) * np.pi / 10)
    else:
        occupancy_factor = 0.15
    
    temp = 20 + 5 * np.sin((hour - 6) * np.pi / 12)
    temp_factor = max(0, (temp - 18) * 0.03) if temp > 18 else max(0, (18 - temp) * 0.02)
    
    value = base * occupancy_factor + base * temp_factor
    value += random.gauss(0, base * 0.05)
    
    if anomaly_active and building_id == "Building_A" and (hour >= 22 or hour <= 5):
        value = 5000 + random.uniform(-200, 200)
        print(f"[ANOMALY] Spiking {building_id} to {value:.0f} kW")
    
    value = max(50, value)
    
    prediction = predict_energy(models, building_id, hour, temp)
    
    return {
        "sensor_id": sensor_id,
        "type": "energy",
        "value": round(value, 2),
        "prediction": prediction,
        "timestamp": datetime.now().isoformat()
    }


def generate_air_quality_data():
    """Generate air quality reading (no ML prediction)."""
    base_aqi = 42
    hour = datetime.now().hour
    
    if 7 <= hour <= 9 or 17 <= hour <= 19:
        aqi = base_aqi + random.uniform(20, 60)
    else:
        aqi = base_aqi + random.uniform(-10, 20)
    
    aqi = max(0, min(500, aqi))
    
    return {
        "sensor_id": "air_quality_01",
        "type": "environmental",
        "value": round(aqi, 1),
        "prediction": None,
        "timestamp": datetime.now().isoformat()
    }


# =============================================================================
# Backend Communication
# =============================================================================

def send_to_backend(payload):
    """Send sensor data to FastAPI backend."""
    try:
        resp = requests.post(BACKEND_URL, json=payload, timeout=5)
        if resp.status_code == 200:
            result = resp.json()
            return True, result
        else:
            print(f"[WARN] Backend returned {resp.status_code}: {resp.text[:100]}")
            return False, None
    except requests.exceptions.ConnectionError:
        print("[ERROR] Cannot connect to backend. Is uvicorn running?")
        return False, None
    except Exception as e:
        print(f"[ERROR] Request failed: {e}")
        return False, None


# =============================================================================
# Storm Mode Control
# =============================================================================

def storm_control():
    """Listen for keyboard input to trigger storm mode."""
    global running, storm_active, storm_intensity
    
    print("\n[CONTROLS]")
    print("  's' + Enter = Start storm mode")
    print("  'x' + Enter = Stop storm mode")
    print("  'q' + Enter = Quit simulator")
    print()
    
    while running:
        try:
            cmd = input().strip().lower()
            if cmd == 's':
                storm_active = True
                storm_intensity = 100
                print("[STORM] Storm mode ACTIVATED - Rain intensity ramping up")
            elif cmd == 'x':
                storm_active = False
                storm_intensity = 0
                print("[STORM] Storm mode DEACTIVATED")
            elif cmd == 'q':
                running = False
                print("[QUIT] Shutting down simulator...")
        except EOFError:
            break
        except Exception:
            break


# =============================================================================
# Main Loop
# =============================================================================

def run_simulator():
    """Main simulator loop."""
    global running, storm_active, storm_intensity, anomaly_active, anomaly_counter
    
    print("=" * 60)
    print("  KGP-TWIN DATA SIMULATOR ('The Engine')")
    print("=" * 60)
    print(f"  Backend: {BACKEND_URL}")
    print(f"  Interval: {INTERVAL_SECONDS}s")
    print(f"  Storm auto-trigger: {STORM_DELAY_SECONDS}s")
    print()
    
    # Load models
    models = load_models()
    print()
    
    # Check backend connection
    print("[CHECK] Testing backend connection...")
    try:
        resp = requests.get("http://localhost:8000/", timeout=3)
        if resp.status_code == 200:
            print("[OK] Backend is running")
        else:
            print(f"[WARN] Backend returned {resp.status_code}")
    except Exception as e:
        print(f"[ERROR] Backend not reachable: {e}")
        print("[INFO] Start backend with: uvicorn main:app --reload")
        return
    
    print()
    print("[START] Simulator running. Press 's' to trigger storm, 'q' to quit.")
    print("-" * 60)
    
    start_time = time.time()
    cycle = 0
    
    while running:
        cycle += 1
        elapsed = time.time() - start_time
        
        # Auto-trigger storm after delay
        if not storm_active and elapsed >= STORM_DELAY_SECONDS:
            storm_active = True
            storm_intensity = 100
            print(f"\n[AUTO-STORM] Triggered after {STORM_DELAY_SECONDS}s - Rain intensity: {storm_intensity} mm/hr\n")
        
        # Ramp storm intensity
        if storm_active and storm_intensity < 300:
            storm_intensity = min(300, storm_intensity + random.uniform(15, 30))
            print(f"[STORM] Rain intensity: {storm_intensity:.0f} mm/hr")
        
        # Trigger energy anomaly periodically
        anomaly_counter += 1
        if anomaly_counter >= 15 and not anomaly_active:
            if random.random() < 0.3:
                anomaly_active = True
                print("\n[ANOMALY] Energy spike triggered for Building A\n")
        
        if anomaly_active and anomaly_counter >= 20:
            anomaly_active = False
            anomaly_counter = 0
        
        # Generate and send data for each sensor
        print(f"\n[Cycle {cycle}] {datetime.now().strftime('%H:%M:%S')}")
        
        # 1. Rain gauge
        payload = generate_rain_data(models, storm_active, storm_intensity)
        success, result = send_to_backend(payload)
        risk = payload["prediction"].get("risk_score", 0) if payload["prediction"] else 0
        status = "OK" if success else "FAIL"
        print(f"  [{status}] {payload['sensor_id']}: {payload['value']} mm/hr (risk={risk:.2f})")
        
        # 2. Smart meters
        for sensor_id in ["smart_meter_A", "smart_meter_B", "smart_meter_C"]:
            building_id = SENSORS[sensor_id]["building_id"]
            payload = generate_energy_data(models, sensor_id, building_id, anomaly_active)
            success, result = send_to_backend(payload)
            is_anomaly = payload["prediction"].get("is_anomaly", False) if payload["prediction"] else False
            status = "OK" if success else "FAIL"
            anomaly_flag = " [ANOMALY]" if is_anomaly else ""
            print(f"  [{status}] {sensor_id}: {payload['value']:.1f} kW{anomaly_flag}")
        
        # 3. Air quality
        payload = generate_air_quality_data()
        success, result = send_to_backend(payload)
        status = "OK" if success else "FAIL"
        print(f"  [{status}] air_quality_01: {payload['value']} AQI")
        
        # Wait for next cycle
        time.sleep(INTERVAL_SECONDS)
    
    print("\n[STOP] Simulator stopped.")


# =============================================================================
# Entry Point
# =============================================================================

if __name__ == "__main__":
    # Handle Ctrl+C gracefully
    def signal_handler(sig, frame):
        global running
        print("\n[INTERRUPT] Shutting down...")
        running = False
        sys.exit(0)
    
    signal.signal(signal.SIGINT, signal_handler)
    
    # Start input listener in background thread
    input_thread = threading.Thread(target=storm_control, daemon=True)
    input_thread.start()
    
    # Run simulator
    run_simulator()

# KGP-Twin Flood Simulation Extension

NVIDIA Omniverse Kit extension for real-time CFD flood simulation using PhysX 5 particles.

## Overview

This extension connects to the KGP-Twin FastAPI backend via WebSocket and triggers fluid simulations when flood alerts are received. Water particles are emitted and collide with the terrain/LiDAR mesh.

## Prerequisites

- NVIDIA Omniverse Code (2023.1.1 or later)
- Python 3.10+ (included with Omniverse)
- KGP-Twin FastAPI backend running on `localhost:8000`

## Installation

### Step 1: Install Python Dependencies

```bash
cd omniverse-extension/exts/kgp.twin.flood
python setup.py
```

### Step 2: Configure Extension Search Path

1. Open **Omniverse Code**
2. Go to **Window > Extensions**
3. Click the **gear icon** (Settings) in the Extension Manager
4. Under **Extension Search Paths**, click **Add**
5. Navigate to and select: `C:\Users\User\Desktop\kgp-twin\omniverse-extension\exts`
6. Click **Apply**

### Step 3: Enable the Extension

1. In the Extension Manager, search for **"KGP-Twin"**
2. Find **"KGP-Twin Flood Simulation"**
3. Toggle the switch to **enable** it
4. The extension window will appear

### Step 4: Start the Backend

Make sure the FastAPI backend is running:

```bash
cd C:\Users\User\Desktop\kgp-twin
uvicorn main:app --reload
```

### Step 5: Connect

1. In the KGP-Twin Flood Control window, click **Connect**
2. The status should change to "Connected" (green)
3. The extension is now listening for flood alerts

## Usage

### Automatic Mode (via WebSocket)

When the FastAPI backend sends a flood alert, the extension automatically:
1. Receives the alert with building_id and depth
2. Creates a PhysX particle system at the building location
3. Emits water particles that flow over the terrain

### Manual Mode

You can also trigger simulations manually:
1. Set the desired particle count and flow rate
2. Click **Spawn Flood** to create a simulation at Technology Hall
3. Click **Stop All** to remove all active simulations

## Configuration

### Building Positions

Edit `flood_simulation.py` to adjust building coordinates:

```python
BUILDING_POSITIONS = {
    "Building_A": {"x": -200, "y": 100, "z": 0},
    "Building_B": {"x": 50, "y": 150, "z": 0},
    "Building_C": {"x": 0, "y": -100, "z": 0},
}
```

### Particle Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| Particle Count | 5000 | Number of water particles |
| Flow Rate | 10.0 m3/s | Water emission rate |
| Gravity | -9.81 | Gravitational acceleration |

## USD Scene Structure

The extension creates the following hierarchy:

```
/World/
├── KGP_Floods/
│   ├── Building_A_flood/
│   │   ├── particleSystem/
│   │   └── emitter/
│   ├── Building_B_flood/
│   │   ├── particleSystem/
│   │   └── emitter/
│   └── GroundPlane/
```

## Troubleshooting

### "WebSocket not connecting"
- Ensure the FastAPI backend is running on port 8000
- Check firewall settings
- Try running `pip install websocket-client`

### "PhysX not available"
- Ensure Omniverse is version 2023.1.1 or later
- Enable the `omni.physx` extension in Omniverse

### "Particles not visible"
- Check that the USD stage has a valid camera view
- Ensure particles are within the camera frustum
- Adjust particle size in the particle system settings

## Architecture

```
┌─────────────────────┐     WebSocket     ┌──────────────────────┐
│   FastAPI Backend   │ ────────────────> │   Omniverse Extension│
│   (KGP-Twin)       │                   │   (PhysX 5 CFD)     │
└─────────────────────┘                   └──────────────────────┘
         │                                         │
         │ SQL                                    USD
         ▼                                         ▼
┌─────────────────────┐                   ┌──────────────────────┐
│   SQLite Database   │                   │   3D Scene with      │
│   (readings, alerts)│                   │   LiDAR Mesh         │
└─────────────────────┘                   └──────────────────────┘
```

## License

KGP-Twin Digital Twin Prototype - Internal Use Only

# KGP-Twin Omniverse Integration - Modern Setup Guide (2026)

## Overview
NVIDIA deprecated the Omniverse Launcher in October 2025. We now use the **Kit App Template** approach to build and run Omniverse apps.

---

## Step 1: Install Git LFS (Required for 3D Models)

1. Download Git LFS from: https://git-lfs.com/
2. Install it
3. Open terminal and run:
```bash
git lfs install
```

---

## Step 2: Build USD Composer via Kit App Template

Open PowerShell and run these commands:

```bash
# Navigate to where you want to install
cd C:\Users\User\Desktop

# Clone the template repository
git clone https://github.com/NVIDIA-Omniverse/kit-app-template.git
cd kit-app-template

# Checkout latest stable release
git checkout release/106.0.0

# Download Kit SDK (~10GB, takes a few minutes)
python3 fetch_repo_deps.py

# Build USD Composer (Windows)
.\build_app.bat omni.app.create
```

**Note:** If `build_app.bat` fails, try:
```bash
python3 build_app.py omni.app.create
```

---

## Step 3: Launch USD Composer

```bash
cd _build\release\omni.app.create
.\omni.app.create.bat
```

This opens the full Omniverse UI with PhysX and RTX rendering.

---

## Step 4: Run KGP-Twin WebSocket Integration

### Option A: Script Editor (Quick Test)

1. Open USD Composer
2. Go to: **Window** → **Script Editor**
3. Paste the code from `script_editor_websocket.py`
4. Make sure FastAPI backend is running: `uvicorn main:app --reload`
5. Click **Execute**

### Option B: Load as Extension (Production)

1. Go to **Window** → **Extensions** → **Gear Icon**
2. Add search path: `C:\Users\User\Desktop\kgp-twin\omniverse-extension\exts`
3. Find "KGP-Twin Flood Simulation" and enable it

---

## Step 5: Test the Integration

1. Start backend:
```bash
cd C:\Users\User\Desktop\kgp-twin
uvicorn main:app --reload
```

2. Start simulator:
```bash
python simulator.py
```

3. Watch the Script Editor console for flood alerts

---

## Troubleshooting

### "fetch_repo_deps.py not found"
- Make sure you're in the `kit-app-template` directory
- Try: `python fetch_repo_deps.py` (without the 3)

### "build_app.bat fails"
- Ensure Python 3.10+ is installed
- Try running as Administrator

### "WebSocket connection refused"
- Check if FastAPI is running on port 8000
- Check firewall settings

### "PhysX not available"
- Ensure you built `omni.app.create` (not a minimal template)
- PhysX is included in USD Composer

---

## Architecture

```
┌─────────────────────┐     WebSocket     ┌──────────────────────┐
│   FastAPI Backend   │ ────────────────> │   USD Composer       │
│   (KGP-Twin)       │                   │   (Script Editor)    │
└─────────────────────┘                   └──────────────────────┘
         │                                         │
         │ SQL                                    USD
         ▼                                         ▼
┌─────────────────────┐                   ┌──────────────────────┐
│   SQLite Database   │                   │   3D Scene with      │
│   (readings, alerts)│                   │   PhysX Particles    │
└─────────────────────┘                   └──────────────────────┘
```

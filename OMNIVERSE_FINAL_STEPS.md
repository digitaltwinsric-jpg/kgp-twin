# KGP-Twin Omniverse Setup - Final Instructions

## Step 1: Clone and Checkout Stable Version

```powershell
# Clone (or skip if already cloned)
git clone https://github.com/NVIDIA-Omniverse/kit-app-template.git
cd kit-app-template

# List available releases
git tag

# Checkout stable release
git checkout v106.1.0
```

## Step 2: Pull Dependencies & Build

```powershell
# Pull SDK dependencies
.\repo.bat pull

# Create app from template
.\repo.bat template new
```

**When wizard prompts:**
- Select: **Application**
- Select: **Kit Base Editor**
- Name: `kgp-twin-app`

```powershell
# Build the app
.\repo.bat build kgp-twin-app
```

## Step 3: Launch Visual Editor

```powershell
# Launch (first time takes 5-8 min to compile shaders)
.\repo.bat launch kgp-twin-app
```

## Step 4: Execute WebSocket Bridge

1. In the 3D window, go to: **Window** → **Script Editor**
2. Paste the WebSocket code from `script_editor_websocket.py`
3. Make sure backend is running: `uvicorn main:app --reload`
4. Click **Execute**

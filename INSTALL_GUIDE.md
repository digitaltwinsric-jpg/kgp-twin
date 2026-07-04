# KGP-Twin Omniverse Extension - Installation Guide

## Step-by-Step Instructions with Screenshots

---

### STEP 1: Install Python Dependencies

Open PowerShell and run:

```powershell
cd C:\Users\User\Desktop\kgp-twin\omniverse-extension\exts\kgp.twin.flood
python setup.py
```

You should see:
```
Installing KGP-Twin Flood Simulation dependencies...
  Installing websocket-client...
  Installing numpy...
Dependencies installed successfully!
```

---

### STEP 2: Open Omniverse Code

1. Click Windows Start Menu
2. Search for "Omniverse Code"
3. Click to open it

Wait for it to load (may take 30-60 seconds first time)

---

### STEP 3: Open Extension Manager

Once Omniverse Code is open:

1. Look at the TOP MENU BAR
2. Click **Window** 
3. Click **Extensions**

A new window called "Extensions" will open.

---

### STEP 4: Add Your Extension Folder

In the Extensions window:

1. Look for a **GEAR ICON** (⚙️) in the top-right corner
2. Click the gear icon - this opens Settings

You will see "Extension Search Paths" section:

3. Click the **+** (plus) button
4. A file browser opens
5. Navigate to: `C:\Users\User\Desktop\kgp-twin\omniverse-extension\exts`
6. Click **Select Folder**
7. Click **Apply** at the bottom

---

### STEP 5: Enable Your Extension

Now in the Extensions window:

1. In the SEARCH BOX at the top, type: `KGP`
2. You should see "KGP-Twin Flood Simulation" appear
3. Click on it to select it
4. On the right side, you'll see details about the extension
5. Toggle the ENABLE switch to ON

The extension is now loaded!

---

### STEP 6: Use the Extension

After enabling, a new panel appears in Omniverse Code:

1. Look for "KGP-Twin Flood Control" panel (usually on the left or right side)
2. Click the **Connect** button
3. Status should turn GREEN showing "Connected"

Now when the FastAPI backend sends a flood alert, Omniverse will automatically create the water simulation!

---

## Troubleshooting

### "Extension not showing up"
- Make sure you added the correct path: `...\omniverse-extension\exts`
- Click Apply after adding the path
- Try refreshing the extensions list

### "Connect button doesn't work"
- Make sure FastAPI backend is running: `uvicorn main:app --reload`
- Check if port 8000 is not blocked

### "No panel visible"
- After enabling, go to Window > KGP-Twin Flood Control
- Or look for it in the menu bar under Window

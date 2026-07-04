"""
KGP-Twin Flood Simulation - Setup Script
Run this to install dependencies for the Omniverse extension.
"""

import subprocess
import sys
import os


def install_requirements():
    """Install required Python packages."""
    requirements = [
        "websocket-client>=1.6.0",
        "numpy>=1.24.0",
    ]

    print("Installing KGP-Twin Flood Simulation dependencies...")
    for req in requirements:
        print(f"  Installing {req}...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", req])

    print("\nDependencies installed successfully!")
    print("\nTo load the extension in Omniverse Code:")
    print("  1. Open Omniverse Code")
    print("  2. Go to Window > Extensions")
    print("  3. Click the gear icon (Extension Manager)")
    print("  4. Add this directory to Extension Search Paths")
    print("  5. Find 'KGP-Twin Flood Simulation' and enable it")


if __name__ == "__main__":
    install_requirements()

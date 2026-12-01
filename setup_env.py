import subprocess
import sys
from pathlib import Path

requirements = Path(__file__).parent / "requirements.txt"

print("Installing required libraries...")

subprocess.check_call([
    sys.executable,
    "-m",
    "pip",
    "install",
    "-r",
    str(requirements)
])

print("Installation completed successfully.")

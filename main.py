"""Start Aetheria Studio on the port assigned by the hosting platform."""

import os
import subprocess
import sys


if __name__ == "__main__":
    raise SystemExit(subprocess.call([
        sys.executable, "-m", "streamlit", "run", "app.py",
        "--server.address=0.0.0.0",
        f"--server.port={os.environ.get('PORT', '8501')}",
        "--server.headless=true",
    ]))

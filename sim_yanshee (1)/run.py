"""
run.py
======
Convenience top-level launcher for the YanShee Simulator.

Usage
-----
    # From the sim_yanshee/ directory:
    python run.py           # uses defaults from .env / config.py
    python run.py 8080      # override port via CLI arg

This file is intentionally thin — all real logic lives in backend/.
"""

import sys
import os

# Ensure the project root is on sys.path so "from backend.xxx import yyy" works
# regardless of where the user invokes this script from.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from backend.main import main   # noqa: E402

if __name__ == "__main__":
    # Optional: allow  python run.py <port>  as a quick override.
    if len(sys.argv) > 1:
        os.environ.setdefault("PORT", sys.argv[1])
    main()

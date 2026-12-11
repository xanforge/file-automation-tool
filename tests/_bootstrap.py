"""Make ``file_automation`` importable without installing the package.

Tests import this first; it puts ``src/`` on ``sys.path`` so the suite runs
with plain ``python -m unittest discover -s tests`` from a fresh clone.
"""

import sys
from pathlib import Path

_SRC = Path(__file__).resolve().parents[1] / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

import sys
from pathlib import Path

# Chapter modules are loaded via tests/helpers.py (importlib), not agents/.
REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))

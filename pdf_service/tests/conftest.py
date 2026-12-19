import sys
from pathlib import Path

# Allow `python -m pytest -q` from inside pdf_service/ to import the package by name.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

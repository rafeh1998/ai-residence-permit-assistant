import sys
from pathlib import Path

# VS Code discovery passes --rootdir=<repo root>, which bypasses backend/pytest.ini's
# pythonpath=. Add each module dir explicitly so imports work under any rootdir.
ROOT = Path(__file__).resolve().parent
for path in (ROOT, ROOT / "backend", ROOT / "integration", ROOT / "pdf_service"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

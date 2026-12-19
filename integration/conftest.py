import sys
from pathlib import Path

# Make `main` (integration app) and the repo packages importable no matter
# which directory pytest is launched from (e.g. VS Code's Test Explorer).
INTEGRATION_DIR = Path(__file__).resolve().parent
REPO_ROOT = INTEGRATION_DIR.parent
for path in (INTEGRATION_DIR, REPO_ROOT):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

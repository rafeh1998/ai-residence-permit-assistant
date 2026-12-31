"""Print the single FastAPI OpenAPI schema for frontend type generation."""

from __future__ import annotations

import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
for path in (REPO_ROOT, REPO_ROOT / "integration"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from integration.main import app  # noqa: E402


if __name__ == "__main__":
    json.dump(app.openapi(), sys.stdout)

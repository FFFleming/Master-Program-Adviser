from __future__ import annotations

import os
import tempfile
from pathlib import Path


TEST_DATA_DIR = Path(tempfile.mkdtemp(prefix="masters-advisor-tests-"))
os.environ.setdefault("MASTERS_ADVISOR_PROGRAM_STORE", str(TEST_DATA_DIR / "programs.json"))

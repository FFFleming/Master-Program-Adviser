from __future__ import annotations

import json
import os
import signal
import subprocess
import sys
from pathlib import Path


def stop_pid(pid: int) -> None:
    if os.name == "nt":
        subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], check=False, capture_output=True, text=True)
    else:
        try:
            os.kill(pid, signal.SIGTERM)
        except ProcessLookupError:
            pass


def main() -> int:
    skill_dir = Path(__file__).resolve().parents[1]
    state_path = skill_dir / ".masters-advisor-server.json"
    if not state_path.exists():
        print("No Masters Advisor server state file found.")
        return 0

    state = json.loads(state_path.read_text(encoding="utf-8"))
    pid = int(state["pid"])
    stop_pid(pid)
    state_path.unlink(missing_ok=True)
    print(f"Stopped Masters Advisor server process: {pid}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

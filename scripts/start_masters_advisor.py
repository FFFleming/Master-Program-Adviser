from __future__ import annotations

import argparse
import json
import os
import socket
import subprocess
import sys
import time
import urllib.request
import venv
from pathlib import Path


def find_free_port(host: str, preferred: int) -> int:
    for port in range(preferred, preferred + 20):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(0.2)
            if sock.connect_ex((host, port)) != 0:
                return port
    raise RuntimeError(f"No free port found from {preferred} to {preferred + 19}")


def health_ok(url: str) -> bool:
    try:
        with urllib.request.urlopen(f"{url}/health", timeout=1.5) as response:
            return response.status == 200
    except Exception:
        return False


def advisor_ok(url: str) -> bool:
    try:
        with urllib.request.urlopen(f"{url}/api/programs", timeout=1.5) as response:
            return response.status == 200 and response.read(1) == b"["
    except Exception:
        return False


def venv_python(venv_dir: Path) -> Path:
    if os.name == "nt":
        return venv_dir / "Scripts" / "python.exe"
    return venv_dir / "bin" / "python"


def ensure_environment(app_dir: Path) -> Path:
    venv_dir = app_dir / ".venv"
    python = venv_python(venv_dir)
    if not python.exists():
        print(f"Creating virtual environment: {venv_dir}")
        venv.EnvBuilder(with_pip=True).create(venv_dir)

    print("Installing / updating Masters Advisor dependencies...")
    subprocess.check_call([str(python), "-m", "pip", "install", "-e", str(app_dir)])
    return python


def start_server(python: Path, app_dir: Path, host: str, port: int) -> subprocess.Popen:
    log_path = app_dir / "masters-advisor.log"
    log_file = log_path.open("a", encoding="utf-8")
    args = [
        str(python),
        "-m",
        "uvicorn",
        "masters_advisor.main:app",
        "--host",
        host,
        "--port",
        str(port),
    ]
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    if os.name == "nt":
        return subprocess.Popen(
            args,
            cwd=app_dir,
            stdout=log_file,
            stderr=subprocess.STDOUT,
            env=env,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
    return subprocess.Popen(
        args,
        cwd=app_dir,
        stdout=log_file,
        stderr=subprocess.STDOUT,
        env=env,
        start_new_session=True,
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Start the Masters Advisor local web app.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", default=8040, type=int)
    parser.add_argument("--no-install", action="store_true", help="Skip pip install if dependencies already exist.")
    args = parser.parse_args()

    skill_dir = Path(__file__).resolve().parents[1]
    app_dir = skill_dir / "assets" / "masters-advisor"
    if not app_dir.exists():
        raise SystemExit(f"Cannot find app directory: {app_dir}")

    requested_url = f"http://{args.host}:{args.port}"
    if advisor_ok(requested_url):
        print(f"Masters Advisor is already running: {requested_url}")
        return 0

    port = find_free_port(args.host, args.port)
    url = f"http://{args.host}:{port}"

    python = venv_python(app_dir / ".venv")
    if args.no_install and not python.exists():
        raise SystemExit("No virtual environment exists yet. Run without --no-install first.")
    if not args.no_install:
        python = ensure_environment(app_dir)

    process = start_server(python, app_dir, args.host, port)
    for _ in range(40):
        if health_ok(url):
            state = {"pid": process.pid, "url": url, "app_dir": str(app_dir)}
            (skill_dir / ".masters-advisor-server.json").write_text(json.dumps(state, indent=2), encoding="utf-8")
            print(f"Masters Advisor started: {url}")
            print("Open this URL in the browser to use the adviser web page.")
            return 0
        if process.poll() is not None:
            raise SystemExit(f"Server exited early. Check log: {app_dir / 'masters-advisor.log'}")
        time.sleep(0.5)

    raise SystemExit(f"Server did not become healthy. Check log: {app_dir / 'masters-advisor.log'}")


if __name__ == "__main__":
    sys.exit(main())

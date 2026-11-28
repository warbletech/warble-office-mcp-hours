#!/usr/bin/env python3
"""Start starling-ex server locally, run test_starling_ex.py, and record starling_ex_demo.cast."""

import json
import os
import subprocess
import sys
import time
from pathlib import Path

DEMO_DIR = Path(__file__).resolve().parent
CAST_PATH = DEMO_DIR / "starling_ex_demo.cast"
CMD = "python assets/demo/starling_ex/test_starling_ex.py"


def main() -> None:
    env = os.environ.copy()
    env["PORT"] = "18080"
    env["STARLING_EX_URL"] = "http://127.0.0.1:18080"

    server = subprocess.Popen(
        [sys.executable, str(DEMO_DIR / "starling_ex" / "server.py")],
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        time.sleep(0.8)
        proc = subprocess.run(
            [sys.executable, str(DEMO_DIR / "starling_ex" / "test_starling_ex.py")],
            env=env,
            capture_output=True,
            text=True,
            check=True,
        )
    finally:
        server.terminate()
        server.wait(timeout=5)

    header = {
        "version": 2,
        "width": 110,
        "height": 34,
        "timestamp": int(time.time()),
        "title": "starling-ex MCP Authorization Demo",
        "env": {"SHELL": "/bin/bash", "TERM": "xterm-256color"},
    }

    events: list[list] = []
    t = 0.2
    prompt = "\x1b[1;32mps@warble\x1b[0m:\x1b[1;34m~/mcp_pune\x1b[0m$ "
    events.append([round(t, 3), "o", prompt])
    t += 0.4
    for ch in CMD:
        events.append([round(t, 3), "o", ch])
        t += 0.03
    events.append([round(t, 3), "o", "\r\n"])
    t += 0.3

    for line in proc.stdout.splitlines():
        events.append([round(t, 3), "o", line + "\r\n"])
        slow = line.startswith("=") or line.strip().startswith(("PREVENTION", "NEGATIVE", "GREEN", "SAMPLE", "SUMMARY"))
        t += 0.18 if slow else 0.05
        if "PASS" in line or "Prevention:" in line:
            t += 0.28

    events.append([round(t + 0.3, 3), "o", prompt])

    with CAST_PATH.open("w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(header) + "\n")
        for ev in events:
            f.write(json.dumps(ev) + "\n")

    print(proc.stdout)
    print(f"Wrote {CAST_PATH} ({len(events)} events)")


if __name__ == "__main__":
    main()

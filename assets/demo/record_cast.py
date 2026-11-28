#!/usr/bin/env python3
"""Generate an asciinema v2 (.cast) recording of mcp_security_demo.py."""

import json
import subprocess
import sys
import time
from pathlib import Path

DEMO_DIR = Path(__file__).resolve().parent
CAST_PATH = DEMO_DIR / "mcp_security_demo.cast"
CMD = "python assets/demo/mcp_security_demo.py"


def main() -> None:
    header = {
        "version": 2,
        "width": 100,
        "height": 32,
        "timestamp": int(time.time()),
        "title": "MCP Server Security & Authorization Demo",
        "env": {"SHELL": "/bin/bash", "TERM": "xterm-256color"},
    }

    events: list[list] = []
    t = 0.2

    # Prompt + simulated typing
    prompt = "\x1b[1;32mps@warble\x1b[0m:\x1b[1;34m~/mcp_pune\x1b[0m$ "
    events.append([round(t, 3), "o", prompt])
    t += 0.4
    for ch in CMD:
        events.append([round(t, 3), "o", ch])
        t += 0.03
    events.append([round(t, 3), "o", "\r\n"])
    t += 0.3

    # Run actual demo script
    proc = subprocess.run(
        [sys.executable, str(DEMO_DIR / "mcp_security_demo.py")],
        capture_output=True,
        text=True,
        check=True,
    )

    for line in proc.stdout.splitlines():
        events.append([round(t, 3), "o", line + "\r\n"])
        t += 0.12 if line.startswith("===") else 0.04
        if line.startswith("==="):
            t += 0.35

    events.append([round(t + 0.3, 3), "o", prompt])

    with CAST_PATH.open("w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(header) + "\n")
        for ev in events:
            f.write(json.dumps(ev) + "\n")

    print(f"Wrote {CAST_PATH} ({len(events)} events)")


if __name__ == "__main__":
    main()

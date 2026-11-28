#!/usr/bin/env python3
"""Record asciinema cast playback into an MP4 via Playwright.

Usage:
  python demo/cast_to_video.py
  python demo/cast_to_video.py --cast starling_ex_demo.cast --out assets/demo/videos/starling_ex_demo.mp4
"""

from __future__ import annotations

import argparse
import http.server
import json
import socketserver
import threading
import time
from pathlib import Path

DEMO_DIR = Path(__file__).resolve().parent
ROOT = DEMO_DIR.parent


def cast_duration(cast_path: Path) -> float:
    last = 0.0
    for line in cast_path.read_text(encoding="utf-8").splitlines()[1:]:
        if not line.strip():
            continue
        last = float(json.loads(line)[0])
    return last


def start_server(directory: Path, port: int = 0) -> tuple[socketserver.TCPServer, int]:
    root = str(directory)

    class Quiet(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=root, **kwargs)

        def log_message(self, format, *args):  # noqa: A003
            return

    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(("127.0.0.1", port), Quiet)
    bound_port = httpd.server_address[1]
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    return httpd, bound_port


def main() -> None:
    parser = argparse.ArgumentParser(description="Record cast playback to MP4")
    parser.add_argument("--cast", default="starling_ex_demo.cast")
    parser.add_argument("--out", default=None)
    parser.add_argument("--port", type=int, default=0, help="0 = ephemeral free port")
    parser.add_argument("--width", type=int, default=1280)
    parser.add_argument("--height", type=int, default=800)
    parser.add_argument("--title", default="starling-ex MCP Authorization Demo")
    parser.add_argument("--pad-end", type=float, default=1.5, help="Seconds to hold after cast ends")
    args = parser.parse_args()

    cast_path = DEMO_DIR / args.cast
    if not cast_path.exists():
        raise SystemExit(f"Cast not found: {cast_path}")

    out_path = Path(args.out) if args.out else DEMO_DIR / "videos" / (cast_path.stem + ".mp4")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    # Playwright writes into a directory; we rename the produced webm/mp4 after.
    record_dir = out_path.parent / f".pw-{out_path.stem}"
    if record_dir.exists():
        for p in record_dir.iterdir():
            p.unlink()
        record_dir.rmdir()
    record_dir.mkdir(parents=True, exist_ok=True)

    duration = cast_duration(cast_path)
    # CDN + player init can add several seconds beyond cast wall-clock.
    timeout_ms = int((duration + args.pad_end + 45) * 1000)

    try:
        from playwright.sync_api import sync_playwright
    except ImportError as exc:
        raise SystemExit(
            "Playwright is required. Install with:\n"
            "  pip install playwright\n"
            "  python -m playwright install chromium"
        ) from exc

    httpd, port = start_server(DEMO_DIR, args.port)
    url = (
        f"http://127.0.0.1:{port}/cast_player.html"
        f"?cast={args.cast}&title={args.title.replace(' ', '%20')}"
    )
    print(f"Serving {DEMO_DIR} on :{port}")
    print(f"Cast duration ≈ {duration:.1f}s → recording {url}")

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(
                viewport={"width": args.width, "height": args.height},
                record_video_dir=str(record_dir),
                record_video_size={"width": args.width, "height": args.height},
            )
            page = context.new_page()
            page.on("pageerror", lambda err: print(f"PAGEERROR: {err}"))
            page.on("console", lambda msg: print(f"CONSOLE[{msg.type}]: {msg.text}") if msg.type in ("error", "warning") else None)
            page.goto(url, wait_until="networkidle")
            # Wait until player signals completion (event or cast-duration fallback).
            page.wait_for_function(
                "() => window.__DEMO_COMPLETE__ === true || document.title === 'DEMO_COMPLETE'",
                timeout=timeout_ms,
            )
            time.sleep(args.pad_end)
            context.close()
            browser.close()
    finally:
        httpd.shutdown()
        httpd.server_close()

    videos = list(record_dir.glob("*.webm")) + list(record_dir.glob("*.mp4"))
    if not videos:
        raise SystemExit(f"No video produced in {record_dir}")
    src = videos[0]
    # Prefer keeping original container; rename to requested stem.
    final = out_path.with_suffix(src.suffix)
    if final.exists():
        final.unlink()
    src.replace(final)
    try:
        record_dir.rmdir()
    except OSError:
        pass

    # Optional remux/transcode to mp4 if a full ffmpeg (with libx264) is available.
    if final.suffix.lower() == ".webm" and out_path.suffix.lower() == ".mp4":
        import shutil
        import subprocess

        ffmpeg = shutil.which("ffmpeg")
        if ffmpeg:
            tmp = out_path.with_suffix(".tmp.mp4")
            cmd = [
                ffmpeg,
                "-y",
                "-i",
                str(final),
                "-c:v",
                "libx264",
                "-pix_fmt",
                "yuv420p",
                "-movflags",
                "+faststart",
                "-an",
                str(tmp),
            ]
            print("Transcoding webm → mp4 with ffmpeg…")
            proc = subprocess.run(cmd, capture_output=True, text=True)
            if proc.returncode == 0:
                final.unlink(missing_ok=True)
                tmp.replace(out_path)
                final = out_path
            else:
                print("ffmpeg transcode failed; keeping webm.")
                print(proc.stderr[-500:] if proc.stderr else "")
                tmp.unlink(missing_ok=True)
        else:
            print("System ffmpeg not found; keeping Playwright webm (widely playable).")

    size_mb = final.stat().st_size / (1024 * 1024)
    print(f"Wrote {final} ({size_mb:.2f} MiB)")


if __name__ == "__main__":
    main()

"""Background helper to periodically retry reserving a Colab GPU session.

Exits 0 as soon as the session is allocated (waking up the parent agent when
run as a background task), 1 if max retries are exhausted, or 2 on fatal errors.
"""

from __future__ import annotations

import argparse
import signal
import subprocess
import sys
import time
from datetime import datetime

FATAL_MARKERS = (
    "401",
    "403",
    "unauthorized",
    "unauthenticated",
    "not logged in",
    "invalid",
    "already exists",
    "backend rejected accelerator",
    "entitlement",
)


def now_str() -> str:
    return datetime.now().strftime("%H:%M:%S")


def is_fatal(output: str) -> bool:
    low = output.lower()
    return any(m in low for m in FATAL_MARKERS)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Retry reserving a Colab GPU session until allocated or max retries reached."
    )
    parser.add_argument("-s", "--session", required=True, help="Colab session name")
    parser.add_argument("--gpu", default="L4", choices=["L4", "T4", "A100", "H100", "G4"])
    parser.add_argument("--max-retries", type=int, default=5, help="Max attempts (default: 5)")
    parser.add_argument("--interval", type=int, default=120, help="Seconds between retries (default: 120)")
    parser.add_argument("--colab-bin", default="colab", help=argparse.SUPPRESS)
    args = parser.parse_args()

    stopped = False

    def handle_sig(_signum, _frame):
        nonlocal stopped
        stopped = True
        print(f"[{now_str()}] Cancelled.", flush=True)
        sys.exit(130)

    signal.signal(signal.SIGINT, handle_sig)
    if hasattr(signal, "SIGTERM"):
        signal.signal(signal.SIGTERM, handle_sig)

    cmd = [args.colab_bin, "new", "-s", args.session, "--gpu", args.gpu]
    print(
        f"[{now_str()}] Watching for {args.gpu} session '{args.session}' "
        f"(max_retries={args.max_retries}, interval={args.interval}s)",
        flush=True,
    )

    for attempt in range(1, args.max_retries + 1):
        if stopped:
            return 130
        print(f"[{now_str()}] Attempt {attempt}/{args.max_retries}: {' '.join(cmd)}", flush=True)
        try:
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=90)
        except subprocess.TimeoutExpired:
            print(f"[{now_str()}] Attempt {attempt} timed out after 90s.", flush=True)
            res = None
        except FileNotFoundError:
            print(f"[{now_str()}] FATAL: '{args.colab_bin}' not found in PATH.", flush=True)
            return 2

        if res is not None:
            combined = "\n".join(p.strip() for p in (res.stdout, res.stderr) if p and p.strip())
            if res.returncode == 0:
                print(f"[{now_str()}] RESERVED: session='{args.session}' gpu='{args.gpu}'", flush=True)
                if combined:
                    print(combined, flush=True)
                return 0
            if combined:
                print(f"[{now_str()}] Refused (exit={res.returncode}): {combined}", flush=True)
            if is_fatal(combined):
                print(f"[{now_str()}] FATAL error detected — stopping retries.", flush=True)
                return 2

        if attempt < args.max_retries:
            print(f"[{now_str()}] Waiting {args.interval}s before next attempt...", flush=True)
            time.sleep(args.interval)

    print(
        f"[{now_str()}] Exhausted {args.max_retries} attempts without acquiring {args.gpu}.",
        flush=True,
    )
    return 1


if __name__ == "__main__":
    raise SystemExit(main())

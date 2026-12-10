"""Read-only warm-up & liveness probe for the public FastAPI Cloud backend.

Usage:
    python tools/warmup_public.py
    python tools/warmup_public.py --base-url https://sportmate-backend.fastapicloud.dev
"""

from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.request

DEFAULT_BASE_URL = "https://sportmate-backend.fastapicloud.dev"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) SportsBuddyWarmup/0.2",
}


def probe(url: str, timeout: int = 30) -> tuple[int, float, int]:
    req = urllib.request.Request(url, headers=HEADERS, method="GET")
    t0 = time.perf_counter()
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        body = resp.read()
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        return resp.status, elapsed_ms, len(body)


def main() -> int:
    parser = argparse.ArgumentParser(description="Warm up SportsBuddy public backend")
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL)
    parser.add_argument("--rounds", type=int, default=2)
    args = parser.parse_args()

    base = args.base_url.rstrip("/")
    endpoints = ["/health", "/sports", "/activities?status=open", "/docs"]
    results = []

    for round_idx in range(1, args.rounds + 1):
        for ep in endpoints:
            status, elapsed_ms, size = probe(base + ep)
            results.append(
                {
                    "round": round_idx,
                    "endpoint": ep,
                    "status": status,
                    "elapsed_ms": round(elapsed_ms, 1),
                    "bytes": size,
                }
            )
            print(
                f"[round {round_idx}] GET {ep:<26} -> {status} "
                f"({elapsed_ms:6.1f} ms, {size} B)"
            )
            if status != 200:
                return 1

    print(json.dumps({"base_url": base, "ok": True, "probes": results}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())

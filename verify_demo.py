#!/usr/bin/env python3
"""Reproducible smoke checks and latency samples; synthetic tickets only."""

import argparse
import json
import math
import statistics
import time
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

CASES = [
    ("Credentials were refused; the authenticator code was rejected.", "ACCESS"),
    ("The identity portal says denied after I tried to authenticate.", "ACCESS"),
    ("My password is refused and recovery isn't working.", "ACCESS"),
    ("The wireless signal drops during uploads in the library.", "CONNECTIVITY"),
    ("I see packet loss on the hotspot during class.", "CONNECTIVITY"),
    ("Our Ethernet cable was unplugged, and the connection timed out.", "CONNECTIVITY"),
    ("The toner spilled and there's a paper jam.", "DEVICES"),
    ("The mouse pointer is frozen, but the computer is otherwise working.", "DEVICES"),
    ("The projector display lost the picture again.", "DEVICES"),
    ("Where do I request support for a previous question?", "GENERAL"),
    ("Hello there", "GENERAL"),
    ("XYZABC 987", "GENERAL"),
]


def run(base, repeats):
    def request(path, ticket=None, rules=False):
        payload = None if ticket is None else ticket.encode("utf-8")
        req = Request(base + path, data=payload)
        if payload is not None:
            req.add_header("Content-Type", "text/plain; charset=utf-8")
            if rules:
                req.add_header("X-Rules-Only", "true")
        with urlopen(req, timeout=25) as response:
            return json.load(response)

    def expect_status(path, ticket, expected):
        try:
            request(path, ticket)
        except HTTPError as exc:
            if exc.code == expected:
                return
            raise
        raise RuntimeError(f"Expected HTTP {expected} from {path}")

    health = request("/health")
    if health["status"] != "ok":
        raise RuntimeError(f"Unexpected health: {health}")
    expect_status("/triage", None, 405)
    expect_status("/triage", " ", 400)
    expect_status("/triage", "x" * 4001, 413)
    before = request("/metrics")
    report = {}
    for policy, forced in (("default", False), ("forced_rules", True)):
        samples, modes, misses = [], {}, []
        for _ in range(repeats):
            for num, (ticket, expected) in enumerate(CASES, 1):
                start = time.perf_counter()
                result = request("/triage", ticket, rules=forced)
                samples.append((time.perf_counter() - start) * 1000)
                mode = result["mode"]
                if mode not in ("RULES", "LOCAL_MODEL") or (forced and mode != "RULES"):
                    raise RuntimeError(f"Unexpected routing mode: {mode}")
                modes[mode] = modes.get(mode, 0) + 1
                if result["route"] != expected:
                    misses.append(num)
        report[policy] = dict(
            requests=len(samples), matched=len(samples) - len(misses),
            nonmatching_case_ids=sorted(set(misses)), modes=modes,
            p50_ms=round(statistics.median(samples), 3),
            p95_ms=round(sorted(samples)[math.ceil(len(samples) * .95) - 1], 3),
        )
    after = request("/metrics")
    observed = after["tickets"] - before["tickets"]
    expected = 2 * len(CASES) * repeats
    if not report["default"]["modes"].get("LOCAL_MODEL"):
        raise RuntimeError("Default path never used the built-in classifier")
    if report["default"]["nonmatching_case_ids"] or observed < expected:
        raise RuntimeError(f"Default route or metrics smoke check failed: {report}; counter delta {observed}")
    return dict(target=base, synthetic_cases=len(CASES), repeats=repeats, health=health,
                input_rejections_verified=[400, 405, 413],
                ticket_counter_delta=observed, comparison=report)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("url", help="Base URL, e.g. http://127.0.0.1:8080")
    parser.add_argument("--repeats", type=int, default=1, choices=range(1, 11))
    args = parser.parse_args()
    url = urlsplit(args.url)
    if url.scheme not in ("http", "https") or not url.hostname or url.username or url.query or url.fragment:
        parser.error("Supply an HTTP(S) base URL without credentials, query, or fragment")
    print(json.dumps(run(args.url.rstrip("/"), args.repeats), indent=2))

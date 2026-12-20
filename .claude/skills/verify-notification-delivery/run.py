#!/usr/bin/env python3
"""Model-check notification delivery with TLC and compare each run to its recorded outcome.

Usage: python3 .claude/skills/verify-notification-delivery/run.py [--only NAME ...] [--list]

Exit 0 when every run matches its recorded outcome, 1 on any mismatch, 2 on a tool error.
Needs Java 11 or later: $JAVA, then $JAVA_HOME/bin/java, then `java` on PATH.
tla2tools.jar: $TLA2TOOLS_JAR, else downloaded once to ~/.cache/ai-invest-tla/ and checked by SHA-256.
"""
from __future__ import annotations

import argparse
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
TLA_VERSION = "1.7.4"
TLA_URL = f"https://github.com/tlaplus/tlaplus/releases/download/v{TLA_VERSION}/tla2tools.jar"
TLA_SHA256 = "936a262061c914694dfd669a543be24573c45d5aa0ff20a8b96b23d01e050e88"

CURRENT = {
    "Events": "{e1, e2}",
    "Senders": "{s1, s2}",
    "MaxAttempts": "3",
    "MaxCrashes": "1",
    "CountAttempts": "TRUE",
}
PR7 = {
    "Events": "{e1, e2}",
    "Senders": "{s1, s2}",
    "MaxAttempts": "5",
    "MaxCrashes": "1",
    "AtomicClaim": "TRUE",
    "ReclaimExpired": "TRUE",
    "GuardedRecord": "TRUE",
    "SendOutlivesLease": "FALSE",
}

# name, module, constants, check, expected, meaning
# check: ("INVARIANT", name) or ("PROPERTY", name). expected: "pass" or "violated".
RUNS = [
    ("current-duplicate", "NotificationDeliveryCurrent", CURRENT,
     ("INVARIANT", "NoUnexplainedDuplicate"), "violated",
     "FINDING N-04: two senders send the same event; no crash needed"),
    ("current-terminal", "NotificationDeliveryCurrent", CURRENT,
     ("PROPERTY", "TerminalIsFinal"), "violated",
     "FINDING N-04: a stale sender overwrites a committed 'sent' with 'failed'"),
    ("current-settles", "NotificationDeliveryCurrent", CURRENT,
     ("PROPERTY", "EveryEventSettles"), "pass",
     "every event ends sent or failed"),
    ("current-one-sender-no-crash", "NotificationDeliveryCurrent",
     {**CURRENT, "Senders": "{s1}", "MaxCrashes": "0"},
     ("INVARIANT", "NoUnexplainedDuplicate"), "pass",
     "control: with one sender and no crash there is no duplicate"),
    ("current-one-sender-crash", "NotificationDeliveryCurrent",
     {**CURRENT, "Senders": "{s1}"},
     ("INVARIANT", "NoUnexplainedDuplicate"), "violated",
     "FINDING N-04: one exception rolls back the whole batch, so earlier sends repeat"),
    ("broken-no-attempt-count", "NotificationDeliveryCurrent",
     {**CURRENT, "CountAttempts": "FALSE"},
     ("PROPERTY", "EveryEventSettles"), "violated",
     "broken variant: without `event.attempts += 1` a failing event retries forever"),
    ("pr7-duplicate", "NotificationDeliveryPR7", PR7,
     ("INVARIANT", "NoUnexplainedDuplicate"), "pass",
     "PR-7 design: duplicates only from a crash right after a send"),
    ("pr7-terminal", "NotificationDeliveryPR7", PR7,
     ("PROPERTY", "TerminalIsFinal"), "pass",
     "PR-7 design: terminal status never changes"),
    ("pr7-settles", "NotificationDeliveryPR7", PR7,
     ("PROPERTY", "EveryEventSettles"), "pass",
     "PR-7 design: no event stays pending or sending forever"),
    ("broken-pr7-split-claim", "NotificationDeliveryPR7", {**PR7, "AtomicClaim": "FALSE"},
     ("INVARIANT", "NoUnexplainedDuplicate"), "violated",
     "broken variant: SELECT then UPDATE in two steps lets two senders claim one row"),
    ("broken-pr7-no-reclaim", "NotificationDeliveryPR7", {**PR7, "ReclaimExpired": "FALSE"},
     ("PROPERTY", "EveryEventSettles"), "violated",
     "broken variant: a crash leaves the row 'sending' forever"),
    ("pr7-lease-too-short", "NotificationDeliveryPR7", {**PR7, "SendOutlivesLease": "TRUE"},
     ("INVARIANT", "NoUnexplainedDuplicate"), "violated",
     "assumption check: if a live send outlasts the 2-minute lease, a second sender resends"),
    ("pr7-lease-too-short-guarded", "NotificationDeliveryPR7", {**PR7, "SendOutlivesLease": "TRUE"},
     ("PROPERTY", "TerminalIsFinal"), "pass",
     "the guarded result write keeps terminal status final even then"),
    ("broken-pr7-lease-too-short-unguarded", "NotificationDeliveryPR7",
     {**PR7, "SendOutlivesLease": "TRUE", "GuardedRecord": "FALSE"},
     ("PROPERTY", "TerminalIsFinal"), "violated",
     "broken variant: an unguarded late result write reverts 'sent'"),
]


def find_java() -> str:
    candidates = []
    if os.environ.get("JAVA"):
        candidates.append(os.environ["JAVA"])
    if os.environ.get("JAVA_HOME"):
        candidates.append(str(Path(os.environ["JAVA_HOME"]) / "bin" / "java"))
    if shutil.which("java"):
        candidates.append(shutil.which("java"))
    for java in candidates:
        try:
            probe = subprocess.run([java, "-version"], capture_output=True, text=True, timeout=30)
        except (OSError, subprocess.TimeoutExpired):
            continue
        if probe.returncode == 0:
            return java
    sys.exit("No working Java. Install a JDK 11+ (tested: Temurin 21.0.5+11, "
             "`brew install --cask temurin@21`) or set JAVA=/path/to/bin/java.")


def find_jar() -> Path:
    if os.environ.get("TLA2TOOLS_JAR"):
        jar = Path(os.environ["TLA2TOOLS_JAR"])
    else:
        jar = Path.home() / ".cache" / "ai-invest-tla" / f"tla2tools-{TLA_VERSION}.jar"
        if not jar.exists():
            jar.parent.mkdir(parents=True, exist_ok=True)
            print(f"Downloading tla2tools.jar v{TLA_VERSION} to {jar}")
            urllib.request.urlretrieve(TLA_URL, jar)
    digest = hashlib.sha256(jar.read_bytes()).hexdigest()
    if digest != TLA_SHA256:
        sys.exit(f"{jar} has SHA-256 {digest}, expected {TLA_SHA256} (tla2tools v{TLA_VERSION}).")
    return jar


def write_cfg(path: Path, constants: dict[str, str], check: tuple[str, str]) -> None:
    lines = ["SPECIFICATION Spec", "CONSTANTS", "    NoEvent = NoEvent"]
    model_values = set()
    for key, value in constants.items():
        model_values.update(re.findall(r"[a-z]\d+", value))
        lines.append(f"    {key} = {value}")
    for mv in sorted(model_values):
        lines.append(f"    {mv} = {mv}")
    lines += ["INVARIANT TypeOK", f"{check[0]} {check[1]}"]
    path.write_text("\n".join(lines) + "\n")


def classify(output: str, prop: str) -> str:
    """pass, violated (the checked property broke), or error (anything else, TypeOK included)."""
    if "Model checking completed. No error has been found." in output:
        return "pass"
    if f"Error: Invariant {prop} is violated." in output or \
            f"Error: Action property {prop} is violated." in output or \
            "Error: Temporal properties were violated." in output:
        return "violated"
    return "error"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", nargs="*", help="run only these names")
    parser.add_argument("--list", action="store_true")
    args = parser.parse_args()

    runs = [r for r in RUNS if not args.only or r[0] in args.only]
    if args.list:
        for name, module, _, check, expected, meaning in RUNS:
            print(f"{name:40} {module:30} {check[1]:24} {expected:9} {meaning}")
        return 0

    java, jar = find_java(), find_jar()
    out_root = Path(tempfile.mkdtemp(prefix="notification-tla-"))
    mismatches = errors = 0
    for name, module, constants, check, expected, meaning in runs:
        work = out_root / name
        work.mkdir()
        shutil.copy(HERE / f"{module}.tla", work)
        write_cfg(work / f"{name}.cfg", constants, check)
        started = time.time()
        proc = subprocess.run(
            [java, "-XX:+UseParallelGC", "-cp", str(jar), "tlc2.TLC",
             "-config", f"{name}.cfg", "-workers", "auto", "-deadlock",
             "-metadir", str(work / "states"), f"{module}.tla"],
            cwd=work, capture_output=True, text=True,
        )
        log = work / "tlc.out"
        log.write_text(proc.stdout + proc.stderr)
        actual = classify(proc.stdout, check[1])
        states = re.findall(r"([\d,]+) distinct states found", proc.stdout)
        if actual == "error":
            verdict, errors = "TOOL-ERROR", errors + 1
        elif actual != expected:
            verdict, mismatches = "MISMATCH", mismatches + 1
        elif actual == "violated" and meaning.startswith("FINDING"):
            verdict = "FINDING"
        else:
            verdict = "OK"
        print(f"{verdict:10} {name:40} {check[1]:24} expected={expected:8} actual={actual:8} "
              f"states={states[-1] if states else '?':>8} {time.time() - started:5.1f}s")
        print(f"{'':10} {meaning}")
        if verdict in ("MISMATCH", "TOOL-ERROR"):
            print(f"{'':10} log: {log}")
    print(f"\nTLC logs and counterexample traces: {out_root}")
    if errors:
        return 2
    return 1 if mismatches else 0


if __name__ == "__main__":
    sys.exit(main())

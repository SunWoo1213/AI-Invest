"""Call the verification backend as a seeded persona.

  api.py [--as PERSONA] [--out DIR] [--quiet] METHOD PATH [JSON_BODY]

Prints the HTTP status to stderr and the response body to stdout. Exit code 0 for 2xx, 1 otherwise.
With --out, appends {method, path, persona, status, body} to DIR/api.jsonl as evidence.
Use it for side-effect checks and for steps that have no UI entry; never as a substitute for a UI path.
"""
import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("--as", dest="persona")
parser.add_argument("--out")
parser.add_argument("--quiet", action="store_true")
parser.add_argument("method")
parser.add_argument("path")
parser.add_argument("body", nargs="?")
args = parser.parse_args()

run_dir = Path(os.environ["RUN_DIR"])
headers = {"Content-Type": "application/json"}
if args.persona:
    headers["Authorization"] = f"Bearer {json.loads((run_dir / 'tokens.json').read_text())[args.persona]}"

request = urllib.request.Request(
    os.environ["BACKEND_URL"] + args.path,
    data=args.body.encode() if args.body is not None else None,
    method=args.method.upper(),
    headers=headers,
)
try:
    with urllib.request.urlopen(request, timeout=30) as response:
        status, raw = response.status, response.read()
except urllib.error.HTTPError as error:
    status, raw = error.code, error.read()

text = raw.decode("utf-8", "replace")
try:
    body = json.loads(text) if text else None
except json.JSONDecodeError:
    body = text

if args.out:
    Path(args.out).mkdir(parents=True, exist_ok=True)
    with (Path(args.out) / "api.jsonl").open("a") as handle:
        record = {"method": args.method.upper(), "path": args.path, "persona": args.persona,
                  "request": json.loads(args.body) if args.body else None, "status": status, "body": body}
        handle.write(json.dumps(record, ensure_ascii=False) + "\n")

if not args.quiet:
    print(f"HTTP {status}", file=sys.stderr)
print(json.dumps(body, ensure_ascii=False, indent=None if args.quiet else 2))
sys.exit(0 if 200 <= status < 300 else 1)

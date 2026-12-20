"""Read-only SQL against the verification DB, for side-effect proof.

  db.py [--out DIR --name NAME] "SELECT ..."

Prints rows as a JSON list of objects. With --out, also writes DIR/NAME.json.
The connection is opened with mode=ro, so a write statement fails instead of mutating state.
"""
import argparse
import json
import os
import sqlite3
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("--out")
parser.add_argument("--name", default="db")
parser.add_argument("sql")
args = parser.parse_args()

db_path = Path(os.environ["RUN_DIR"]) / "app.db"
connection = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
connection.row_factory = sqlite3.Row
rows = [dict(row) for row in connection.execute(args.sql).fetchall()]
text = json.dumps(rows, ensure_ascii=False, indent=2, default=str)
if args.out:
    Path(args.out).mkdir(parents=True, exist_ok=True)
    (Path(args.out) / f"{args.name}.json").write_text(json.dumps({"sql": args.sql, "rows": rows}, ensure_ascii=False, indent=2, default=str))
print(text)

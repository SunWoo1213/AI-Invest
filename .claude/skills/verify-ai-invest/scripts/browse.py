"""Drive the verification frontend in headless Chromium with a list of steps, in one browser session.

  vai browse [--as PERSONA] --out DIR [--timeout SECONDS] STEP [STEP ...]

Each STEP is one string: a verb, a space, then its argument taken verbatim (quotes inside are kept).
SELECTOR is any Playwright selector; prefer role=...[name="..."] and text="...".
  goto PATH                      open FRONTEND_URL + PATH
  reload                         reload the page
  click SELECTOR                 click exactly one match (strict)
  fill SELECTOR :: VALUE         type VALUE into exactly one match
  expect SELECTOR                wait until exactly one match is visible
  expect-none SELECTOR           assert zero matches
  expect-api METHOD PATH STATUS  wait for a matching /api response since the last action
  expect-no-api METHOD PATH      assert no matching /api request in the whole session
  shot NAME                      full-page screenshot to DIR/NAME.png
  aria NAME                      ARIA snapshot of <body> to DIR/NAME.aria.yaml

Always writes DIR/steps.log, DIR/network.jsonl (every /api call with status and JSON body),
DIR/console.jsonl (console warnings/errors, page errors, dialogs). On failure writes DIR/FAILED.png and exits 1.
window.confirm dialogs are accepted and logged.
"""
import argparse
import json
import os
import sys
import time
from pathlib import Path
from urllib.parse import urlparse

from playwright.sync_api import expect, sync_playwright

parser = argparse.ArgumentParser()
parser.add_argument("--as", dest="persona")
parser.add_argument("--out", required=True)
parser.add_argument("--timeout", type=float, default=10)
parser.add_argument("steps", nargs="+")
args = parser.parse_args()

out = Path(args.out)
out.mkdir(parents=True, exist_ok=True)
frontend = os.environ["FRONTEND_URL"]
backend = os.environ["BACKEND_URL"]
timeout_ms = int(args.timeout * 1000)

steps_log = (out / "steps.log").open("a")
network_log = (out / "network.jsonl").open("a")
console_log = (out / "console.jsonl").open("a")
responses: list[dict] = []
requests: list[dict] = []


def log(line: str) -> None:
    print(line, flush=True)
    steps_log.write(line + "\n")
    steps_log.flush()


def on_request(request) -> None:
    if request.url.startswith(backend + "/api/"):
        requests.append({"method": request.method, "path": urlparse(request.url).path})


def on_response(response) -> None:
    if not response.url.startswith(backend + "/api/") or response.request.method == "OPTIONS":
        return
    entry = {"t": time.time(), "method": response.request.method, "path": urlparse(response.url).path,
             "query": urlparse(response.url).query, "status": response.status}
    try:
        body = response.request.post_data
        entry["request"] = json.loads(body) if body else None
    except (ValueError, TypeError):
        entry["request"] = body
    try:
        text = response.text()
        entry["body"] = json.loads(text) if len(text) < 20000 else f"<{len(text)} bytes>"
    except Exception:  # body unavailable (redirect, 204) or not JSON
        entry["body"] = None
    responses.append(entry)
    network_log.write(json.dumps(entry, ensure_ascii=False) + "\n")
    network_log.flush()


def record_console(kind: str, text: str) -> None:
    console_log.write(json.dumps({"t": time.time(), "kind": kind, "text": text}, ensure_ascii=False) + "\n")
    console_log.flush()


def wait_api(method: str, path: str, status: int, since: int) -> None:
    deadline = time.time() + args.timeout
    while time.time() < deadline:
        for entry in responses[since:]:
            if entry["method"] == method.upper() and path in entry["path"] and entry["status"] == status:
                return
        page.wait_for_timeout(100)
    seen = [(e["method"], e["path"], e["status"]) for e in responses[since:]]
    raise AssertionError(f"no {method} {path} -> {status} since last action; saw {seen}")


with sync_playwright() as playwright:
    browser = playwright.chromium.launch()
    context = browser.new_context(viewport={"width": 1280, "height": 900}, locale="ko-KR")
    context.set_default_timeout(timeout_ms)
    expect.set_options(timeout=timeout_ms)
    if args.persona:
        token = json.loads((Path(os.environ["RUN_DIR"]) / "tokens.json").read_text())[args.persona]
        context.add_init_script(
            "(() => { if (!sessionStorage.getItem('__verify_seeded')) {"
            f" localStorage.setItem('token', {json.dumps(token)});"
            " sessionStorage.setItem('__verify_seeded', '1'); } })();"
        )
    page = context.new_page()
    page.on("request", on_request)
    page.on("response", on_response)
    page.on("console", lambda m: m.type in ("error", "warning") and record_console(m.type, m.text))
    page.on("pageerror", lambda e: record_console("pageerror", str(e)))

    def on_dialog(dialog) -> None:
        record_console("dialog", f"{dialog.type}: {dialog.message} (accepted)")
        dialog.accept()

    page.on("dialog", on_dialog)

    log(f"# persona={args.persona or 'anonymous'} frontend={frontend} backend={backend}")
    action_mark = 0
    failed = False
    for index, raw in enumerate(args.steps, 1):
        verb, _, arg = raw.strip().partition(" ")
        rest = arg.split()
        started = time.time()
        try:
            if verb == "goto":
                action_mark = len(responses)
                page.goto(frontend + arg)
            elif verb == "reload":
                action_mark = len(responses)
                page.reload()
            elif verb == "click":
                action_mark = len(responses)
                page.locator(arg).click()
            elif verb == "fill":
                action_mark = len(responses)
                selector, _, value = arg.partition(" :: ")
                page.locator(selector).fill(value)
            elif verb == "expect":
                expect(page.locator(arg)).to_be_visible()
            elif verb == "expect-none":
                expect(page.locator(arg)).to_have_count(0)
            elif verb == "expect-api":
                wait_api(rest[0], rest[1], int(rest[2]), action_mark)
            elif verb == "expect-no-api":
                page.wait_for_load_state("networkidle")
                hits = [r for r in requests if r["method"] == rest[0].upper() and rest[1] in r["path"]]
                if hits:
                    raise AssertionError(f"unexpected request(s): {hits}")
            elif verb == "shot":
                page.screenshot(path=str(out / f"{arg}.png"), full_page=True)
            elif verb == "aria":
                (out / f"{arg}.aria.yaml").write_text(page.locator("body").aria_snapshot())
            else:
                raise ValueError(f"unknown step verb: {verb}")
            log(f"ok   {index:02d} {raw}  ({time.time() - started:.1f}s)")
        except Exception as error:  # report the failing step with its reason, then stop
            log(f"FAIL {index:02d} {raw}\n     {type(error).__name__}: {str(error).splitlines()[0]}")
            page.screenshot(path=str(out / "FAILED.png"), full_page=True)
            failed = True
            break
    browser.close()

log(f"# result={'FAIL' if failed else 'PASS'} evidence={out}")
sys.exit(1 if failed else 0)

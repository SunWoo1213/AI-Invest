"""Count DART filings per company over a window using the keyless public search page.

Usage: python3 -I dart_count.py <rawdir> <outjson>
Saves each page's HTML in <rawdir>. Prints only counts and report-type tallies (no filer names).
"""
import datetime as dt
import json
import re
import subprocess
import sys
import time
from collections import Counter, defaultdict

RAW, OUT = sys.argv[1], sys.argv[2]
START, END = "20260922", "20261222"
UA = "research-client/1.0"
COMPANIES = ["삼성전자", "SK하이닉스", "LG에너지솔루션", "삼성바이오로직스", "현대자동차",
             "기아", "셀트리온", "POSCO홀딩스", "NAVER", "KB금융"]
OWNERSHIP = ("임원ㆍ주요주주특정증권등소유상황보고서", "주식등의대량보유상황보고서",
             "최대주주등소유주식변동신고서", "임원ㆍ주요주주", "대량보유")

ROW = re.compile(
    r"openCorpInfoNew\('(\d{8})'.*?title=\"(.*?) 기업개황.*?openReportViewer\('(\d+)'.*?title=\"(.*?) 공시뷰어"
    r".*?<td>(\d{4}\.\d{2}\.\d{2})</td>", re.S)
PAGEINFO = re.compile(r"\[(\d+)/(\d+)\] \[총 (\d+)건\]")


def fetch(params, path):
    args = ["curl", "-s", "-m", "40", "-A", UA, "-o", path, "-w", "%{http_code}", "-X", "POST",
            "https://dart.fss.or.kr/dsab007/detailSearch.ax"]
    for k, v in params.items():
        args += ["--data-urlencode", f"{k}={v}"]
    code = subprocess.run(args, capture_output=True, text=True, timeout=60).stdout
    time.sleep(2)
    return code, open(path, encoding="utf-8", errors="replace").read()


def base(page):
    return {"currentPage": page, "maxResults": 100, "maxLinks": 10, "sort": "date", "series": "desc",
            "startDate": START, "endDate": END, "finalReport": "recent"}


def weekdays():
    holidays = {"2026-09-24", "2026-09-25", "2026-10-05", "2026-10-09"}  # inferred KRX closures
    d, days = dt.date(2026, 9, 22), []
    while d <= dt.date(2026, 12, 22):
        if d.weekday() < 5 and d.isoformat() not in holidays:
            days.append(d.isoformat())
        d += dt.timedelta(days=1)
    return days


result = {"window": [START, END], "requests": 0, "companies": {}}
bdays = weekdays()
result["business_days_inferred"] = len(bdays)
for name in COMPANIES:
    rows, page, code_used, total = [], 1, None, None
    while True:
        p = base(page)
        p["textCrpNm"] = name
        if code_used:
            p["textCrpCik"] = code_used
        http, html = fetch(p, f"{RAW}/dart_{name}_{page}.html")
        result["requests"] += 1
        found = ROW.findall(html)
        if page == 1 and not code_used:
            exact = [c for c, n, *_ in found if n.strip() == name]
            if exact:
                code_used = exact[0]
                # restart page 1 restricted to the corp code
                p["textCrpCik"] = code_used
                http, html = fetch(p, f"{RAW}/dart_{name}_{page}_cik.html")
                result["requests"] += 1
                found = ROW.findall(html)
        m = PAGEINFO.search(html)
        cur, last, total = (int(m.group(1)), int(m.group(2)), int(m.group(3))) if m else (1, 1, None)
        rows += [r for r in found if r[1].strip() == name]
        if cur >= last or page >= 8:
            break
        page += 1
    by_day_all, by_day_corp = defaultdict(int), defaultdict(int)
    types = Counter()
    for _, _, _, title, date in rows:
        day = date.replace(".", "-")
        title = title.strip()
        by_day_all[day] += 1
        own = any(k in title for k in OWNERSHIP)
        if not own:
            by_day_corp[day] += 1
            types[re.sub(r"\[.*?\]|\(.*?\)", "", title).strip()] += 1
    in_b = lambda d: d in set(bdays)
    result["companies"][name] = {
        "corp_code": code_used, "site_total": total, "rows_parsed": len(rows),
        "days_any": len([d for d in by_day_all if in_b(d)]),
        "days_company_disclosure": len([d for d in by_day_corp if in_b(d)]),
        "days_offcalendar": sorted(d for d in by_day_all if not in_b(d)),
        "company_disclosure_types_top": types.most_common(12),
        "last20bd_any": len([d for d in bdays[-20:] if d in by_day_all]),
        "last20bd_company": len([d for d in bdays[-20:] if d in by_day_corp]),
    }
    print(name, json.dumps(result["companies"][name], ensure_ascii=False)[:400], flush=True)
json.dump(result, open(OUT, "w"), ensure_ascii=False, indent=1)

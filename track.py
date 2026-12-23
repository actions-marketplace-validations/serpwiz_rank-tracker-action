#!/usr/bin/env python3
"""Free rank tracker: checks keywords.csv with the SerpWiz rank API and appends to rankings.csv.

Standard library only. Usage: SERPWIZ_API_KEY=sw_live_... python track.py [keywords.csv] [rankings.csv] [RANKINGS.md]
keywords.csv columns: keyword, domain, and optionally gl, hl, depth, location, competitors.
A row with a location (e.g. "Miami, FL") is a Google Maps rank check, with domain as the business's website or name.
"""
import csv, datetime, json, os, sys, time, urllib.error, urllib.parse, urllib.request

API = os.environ.get("SERPWIZ_BASE_URL", "https://api.serpwiz.com")
FIELDS = ["date", "keyword", "domain", "engine", "gl", "location", "position", "change", "url", "competitors", "queries"]


def call(path, params, key, tries=3):
    url = API + path + "?" + urllib.parse.urlencode({k: v for k, v in params.items() if v})
    req = urllib.request.Request(url, headers={"X-API-Key": key, "User-Agent": "serpwiz-rank-tracker-action/1.0"})
    for i in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            body = e.read().decode(errors="replace")
            if e.code in (429, 502, 503, 504) and i < tries - 1:
                time.sleep(int(e.headers.get("Retry-After") or 2 ** i * 2)); continue
            raise SystemExit(f"SerpWiz API error {e.code}: {body[:300]}")
        except urllib.error.URLError:
            if i < tries - 1: time.sleep(2 ** i * 2); continue
            raise


def last_positions(path):
    prev = {}
    if os.path.exists(path):
        with open(path, newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                prev[(r["keyword"], r["domain"], r["gl"], r["location"])] = r["position"]
    return prev


def change(old, new):
    if not old or not new: return "new" if new and not old else ""
    d = int(old) - int(new)
    return f"+{d}" if d > 0 else str(d) if d < 0 else "0"


def main():
    args = sys.argv[1:] + [None] * 3
    kw_file, out_file, md_file = args[0] or "keywords.csv", args[1] or "rankings.csv", args[2] or "RANKINGS.md"
    key = os.environ.get("SERPWIZ_API_KEY") or sys.exit("Set SERPWIZ_API_KEY (free key: https://serpwiz.com/signup)")
    prev, today, rows = last_positions(out_file), datetime.date.today().isoformat(), []
    with open(kw_file, newline="", encoding="utf-8") as f:
        for k in csv.DictReader(f):
            k = {a: (b or "").strip() for a, b in k.items() if a}
            if not k.get("keyword") or not k.get("domain"): continue
            maps = bool(k.get("location"))
            if maps:
                d = call("/v1/google/maps/rank", {"q": k["keyword"], "business": k["domain"], "location": k["location"], "gl": k.get("gl"), "hl": k.get("hl"), "competitors": k.get("competitors")}, key)
            else:
                d = call("/v1/google/rank", {"q": k["keyword"], "domain": k["domain"], "depth": k.get("depth") or "1", "gl": k.get("gl"), "hl": k.get("hl"), "competitors": k.get("competitors")}, key)
            pos = "" if d.get("position") is None else str(d["position"])
            ident = (k["keyword"], k["domain"], k.get("gl", ""), k.get("location", ""))
            rows.append({"date": today, "keyword": k["keyword"], "domain": k["domain"], "engine": "maps" if maps else "google", "gl": k.get("gl", ""),
                         "location": k.get("location", ""), "position": pos, "change": change(prev.get(ident), pos),
                         "url": d.get("url") or d.get("website") or "", "competitors": json.dumps(d.get("competitors") or {}, separators=(",", ":")),
                         "queries": d.get("queries_charged", 1)})
            print(f"{k['keyword']!r} {k['domain']}: {pos or 'not found'}")
    new = not os.path.exists(out_file)
    with open(out_file, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, FIELDS)
        if new: w.writeheader()
        w.writerows(rows)
    with open(md_file, "w", encoding="utf-8") as f:
        f.write(f"# Rankings, {today}\n\n| Keyword | Domain | Where | Position | Change | URL |\n|---|---|---|---|---|---|\n")
        for r in rows:
            where = r["location"] or (r["gl"] or "us").upper()
            f.write(f"| {r['keyword']} | {r['domain']} | {where} | {r['position'] or '—'} | {r['change']} | {r['url']} |\n")
        f.write(f"\n{len(rows)} keywords, {sum(int(r['queries']) for r in rows)} queries. Tracked with [SerpWiz](https://serpwiz.com/rank-tracker).\n")


if __name__ == "__main__":
    main()

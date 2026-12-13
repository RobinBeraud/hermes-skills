#!/usr/bin/env python3
"""Posting cadence check: reads publish dates (CSV or plain text) and reports
gaps, posts per week and weekday spread. Standard library only."""
import argparse, csv, io, re, sys
from collections import Counter
from datetime import date, datetime, timedelta

DATE_HINTS = ("date", "published", "publish", "posted", "created", "fecha", "jour", "time")
FORMATS = ("%Y-%m-%d", "%Y/%m/%d", "%d/%m/%Y", "%m/%d/%Y", "%d.%m.%Y", "%d-%m-%Y",
           "%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M", "%b %d, %Y", "%d %b %Y", "%B %d, %Y", "%d %B %Y")
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def parse_date(text, dayfirst=True):
    s = text.strip().strip('"').replace("Z", "")
    s = re.sub(r"[+-]\d{2}:?\d{2}$", "", s).strip()
    if not s:
        return None
    fmts = list(FORMATS)
    if not dayfirst:
        fmts = [f for f in fmts if f.startswith("%m/")] + [f for f in fmts if not f.startswith("%m/")]
    for f in fmts:
        try:
            return datetime.strptime(s, f).date()
        except ValueError:
            continue
    m = re.match(r"^(\d{4}-\d{2}-\d{2})", s)
    if m:
        try:
            return datetime.strptime(m.group(1), "%Y-%m-%d").date()
        except ValueError:
            return None
    return None


def load_dates(text, column=None, dayfirst=True):
    """Returns (dates, skipped_count)."""
    lines = [l for l in text.splitlines() if l.strip()]
    if not lines:
        return [], 0
    first = lines[0]
    delim = None
    for d in (",", ";", "\t"):
        if d in first:
            delim = d
            break
    dates, skipped = [], 0
    if delim is None:
        for l in lines:
            d = parse_date(l, dayfirst)
            if d:
                dates.append(d)
            else:
                skipped += 1
        return dates, skipped
    rows = list(csv.reader(io.StringIO("\n".join(lines)), delimiter=delim))
    header, body = rows[0], rows[1:]
    idx = None
    if column is not None:
        if column.isdigit() and int(column) < len(header):
            idx = int(column)
        else:
            for i, h in enumerate(header):
                if h.strip().lower() == column.strip().lower():
                    idx = i
        if idx is None:
            sys.exit("Column %r not found. Columns: %s" % (column, ", ".join(header)))
    else:
        for i, h in enumerate(header):
            if any(k in h.lower() for k in DATE_HINTS):
                idx = i
                break
        if idx is None:
            # header may be a data row (no header)
            if parse_date(header[0], dayfirst):
                body, idx = rows, 0
            else:
                sys.exit("No date column found. Columns: %s. Use --column." % ", ".join(header))
    for r in body:
        if idx < len(r):
            d = parse_date(r[idx], dayfirst)
            if d:
                dates.append(d)
            else:
                skipped += 1
        else:
            skipped += 1
    return dates, skipped


def analyse(dates, gap_days=7, today=None):
    ds = sorted(dates)
    out = {"count": len(ds)}
    if not ds:
        return out
    out["first"], out["last"] = ds[0], ds[-1]
    span = (ds[-1] - ds[0]).days + 1
    out["span_days"] = span
    uniq = sorted(set(ds))
    out["same_day_extra"] = len(ds) - len(uniq)
    gaps = []
    for a, b in zip(uniq, uniq[1:]):
        gaps.append(((b - a).days, a, b))
    out["gaps"] = gaps
    out["long_gaps"] = sorted([g for g in gaps if g[0] > gap_days], reverse=True)
    out["longest"] = max(gaps) if gaps else None
    if gaps:
        vals = sorted(g[0] for g in gaps)
        n = len(vals)
        out["median_gap"] = vals[n // 2] if n % 2 else (vals[n // 2 - 1] + vals[n // 2]) / 2
    # weekly counts (ISO weeks, Monday start) including empty weeks
    start = ds[0] - timedelta(days=ds[0].weekday())
    weeks = Counter()
    for d in ds:
        weeks[(d - start).days // 7] += 1
    nweeks = (ds[-1] - start).days // 7 + 1
    per_week = [weeks.get(i, 0) for i in range(nweeks)]
    out["weeks"] = nweeks
    out["empty_weeks"] = [(start + timedelta(weeks=i)) for i, c in enumerate(per_week) if c == 0]
    out["avg_per_week"] = len(ds) / nweeks
    out["busiest_week"] = max(per_week)
    out["weekday"] = Counter(DAYS[d.weekday()] for d in ds)
    if today:
        out["days_since_last"] = (today - ds[-1]).days
    return out


def report(a, gap_days=7):
    if a["count"] == 0:
        return "No usable dates found."
    L = []
    L.append("Posts: %d  (from %s to %s, %d days)" % (a["count"], a["first"], a["last"], a["span_days"]))
    if a.get("same_day_extra"):
        L.append("Posts on a day that already had one: %d" % a["same_day_extra"])
    L.append("Average per calendar week: %.1f  (busiest week: %d)" % (a["avg_per_week"], a["busiest_week"]))
    if "median_gap" in a:
        L.append("Typical gap between posting days (median): %s days" % a["median_gap"])
        g = a["longest"]
        L.append("Longest silence: %d days (%s -> %s)" % g)
    lg = a["long_gaps"]
    L.append("Gaps longer than %d days: %d" % (gap_days, len(lg)))
    for g in lg[:5]:
        L.append("  - %d days between %s and %s" % g)
    ew = a["empty_weeks"]
    L.append("Calendar weeks with zero posts: %d of %d" % (len(ew), a["weeks"]))
    if ew:
        L.append("  First empty weeks (Monday dates): " + ", ".join(str(d) for d in ew[:6]))
    L.append("By weekday: " + "  ".join("%s=%d" % (d, a["weekday"].get(d, 0)) for d in DAYS))
    if "days_since_last" in a:
        L.append("Days since last post: %d" % a["days_since_last"])
    return "\n".join(L)


def selftest():
    sample = "title,Published\nA,2026-01-05\nB,2026-01-07\nC,2026-01-07\nD,2026-01-30\nE,2026-02-02\nF,2026-02-04\n"
    dates, sk = load_dates(sample)
    assert len(dates) == 6 and sk == 0
    a = analyse(dates, 7, today=date(2026, 2, 10))
    assert a["same_day_extra"] == 1
    assert a["longest"][0] == 23, a["longest"]
    assert len(a["long_gaps"]) == 1
    assert a["weeks"] == 5, a["weeks"]
    assert len(a["empty_weeks"]) == 2, a["empty_weeks"]  # weeks of Jan 12 and Jan 19
    assert a["days_since_last"] == 6
    d2, _ = load_dates("2026-03-01\n2026-03-03\nnot a date\n")
    assert len(d2) == 2
    d3, _ = load_dates("a;date\nx;03/04/2026\n")
    assert d3[0] == date(2026, 4, 3)
    d4, _ = load_dates("a;date\nx;03/04/2026\n", dayfirst=False)
    assert d4[0] == date(2026, 3, 4)
    print("selftest OK")


def main():
    p = argparse.ArgumentParser(description="Check posting cadence from publish dates (CSV file or one date per line).")
    p.add_argument("file", nargs="?", help="CSV or text file ('-' for stdin)")
    p.add_argument("--column", help="date column name or index")
    p.add_argument("--gap-days", type=int, default=7, help="report silences longer than this (default 7)")
    p.add_argument("--month-first", action="store_true", help="read 03/04/2026 as March 4 (default: 3 April)")
    p.add_argument("--today", help="YYYY-MM-DD, to show days since last post (default: not shown)")
    p.add_argument("--selftest", action="store_true")
    a = p.parse_args()
    if a.selftest:
        return selftest()
    if not a.file:
        p.error("file required")
    text = sys.stdin.read() if a.file == "-" else open(a.file, encoding="utf-8-sig").read()
    dates, skipped = load_dates(text, a.column, not a.month_first)
    today = parse_date(a.today) if a.today else None
    print(report(analyse(dates, a.gap_days, today), a.gap_days))
    if skipped:
        print("Rows skipped (no readable date): %d" % skipped)


if __name__ == "__main__":
    main()

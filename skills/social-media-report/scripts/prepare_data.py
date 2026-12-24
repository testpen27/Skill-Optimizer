#!/usr/bin/env python3
"""
prepare_data.py — read platform exports and compute the report's numbers.

USAGE:
    python3 prepare_data.py --platform facebook FILE [FILE ...] [--out metrics.json]
    python3 prepare_data.py --platform instagram --year 2026 uploads/*.csv

Covers steps 1-4 of the skill so the arithmetic is the same in every report:

  - maps each column to a metric, using the alias tables in
    references/export-schemas.md (edit that file to teach it a new column name);
  - lists columns it could not map, and columns two metrics both claim;
  - groups daily rows into calendar months, with the days present and missing;
  - totals each metric per month and computes the per-day rate;
  - compares the latest month with the two before it, on the per-day rate,
    and withholds a percentage when the earlier value is under 50;
  - derives the rates (engagement rate on each denominator the export has,
    click rate, net follows) from summed totals, never from averaged rates;
  - gives the latest month's daily values, its peak day, and how many of its
    days fall below the earlier month's typical day, which is the evidence for
    "is this change real or noise?";
  - with --year, lists all twelve months and marks the absent ones.

It prints a summary and writes the full result as JSON. It makes no judgment
calls: an unmapped column that matters is a question for the user, and the
findings, charts and wording are still yours to write.

Files without a date column (a content-type breakdown, an earnings summary)
are reported under "undated_files" with their columns mapped, and left for you
to read directly.
"""

import argparse
import calendar
import json
import re
import sys
from pathlib import Path

import pandas as pd

SCHEMAS = Path(__file__).resolve().parent.parent / "references" / "export-schemas.md"
SMALL_BASE = 50
# Daily counts of unique people cannot be added into a count of unique people
# for the month: someone seen on two days is counted twice.
UNIQUE_FIELDS = {"viewers", "total viewers", "unique viewers", "accounts engaged"}


def norm(name: str) -> str:
    """Lower-case, drop bracketed units and punctuation: 'Watch time (hours)' -> 'watch time'."""
    name = re.sub(r"\(.*?\)", " ", str(name).lower())
    return re.sub(r"[^a-z0-9+]+", " ", name).strip()


def load_schemas() -> dict:
    """{platform: [{"field", "agg", "aliases": [normalised]}]} from the markdown tables."""
    schemas, platform = {}, None
    for line in SCHEMAS.read_text().splitlines():
        heading = re.match(r"^## (\w+)", line)
        if heading:
            platform = heading.group(1).lower()
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if platform is None or len(cells) < 3 or cells[1] not in {"sum", "mean", "last", "date"}:
            continue
        aliases = [norm(a) for a in re.findall(r"`([^`]+)`", cells[2])]
        schemas.setdefault(platform, []).append(
            {"field": cells[0], "agg": cells[1], "aliases": aliases})
    return schemas


def map_columns(columns, schema):
    """Return ({column: field}, [unmatched], {column: [fields]}) for one file."""
    mapped, unmatched, ambiguous = {}, [], {}
    for col in columns:
        hits = [f["field"] for f in schema if norm(col) in f["aliases"]]
        if len(hits) == 1:
            mapped[col] = hits[0]
        elif hits:
            ambiguous[col] = hits
        else:
            unmatched.append(col)
    # Two columns in one file mapped to the same metric is also ambiguous.
    seen = {}
    for col, field in list(mapped.items()):
        if field in seen:
            ambiguous[col] = [field]
            ambiguous.setdefault(seen[field], [field])
            del mapped[col]
        else:
            seen[field] = col
    for col in ambiguous:
        mapped.pop(col, None)
    return mapped, unmatched, ambiguous


def read_table(path: Path) -> pd.DataFrame:
    if path.suffix.lower() in {".xlsx", ".xls"}:
        return pd.read_excel(path)
    return pd.read_csv(path, sep=None, engine="python", encoding="utf-8-sig")


def to_number(series: pd.Series) -> pd.Series:
    if series.dtype == object:
        series = series.astype(str).str.replace(r"[,%$\s]", "", regex=True)
    return pd.to_numeric(series, errors="coerce")


# Engagement-rate denominators to try, in the platform's own terms.
DENOMINATORS = {
    "facebook": ["Viewers", "Views"],
    "instagram": ["Viewers", "Views", "Total followers"],
    "tiktok": ["Post views", "Total viewers", "Total followers"],
    "youtube": ["Engaged views", "Views"],
}
INTERACTION_PARTS = ["Likes", "Comments", "Shares", "Saves", "Favorites", "Reposts"]


def derive(metrics: dict, platform: str) -> dict:
    """Rates computed from the period's summed totals."""
    def total(f):
        m = metrics.get(f, {})
        return m.get("total", m.get("value")) if m.get("available") else None

    out = {}
    interactions, parts = total("Interactions"), None
    if interactions is None:
        parts = [f for f in INTERACTION_PARTS if total(f) is not None]
        interactions = sum(total(f) for f in parts) if parts else None
    if interactions is not None:
        if parts:
            out["Interactions (summed)"] = {"value": interactions, "formula": " + ".join(parts)}
        for den in DENOMINATORS[platform]:
            if total(den):
                out[f"Engagement rate (interactions ÷ {den.lower()})"] = {
                    "value": round(interactions / total(den) * 100, 3), "unit": "%"}
    if platform in {"facebook", "instagram"} and total("Link clicks") is not None and total("Views"):
        out["Click rate (link clicks ÷ views)"] = {
            "value": round(total("Link clicks") / total("Views") * 100, 3), "unit": "%"}
    for gained, lost, name in [("Follows", "Unfollows", "Net follows"),
                               ("Subscribers gained", "Subscribers lost", "Net subscribers")]:
        if total(gained) is not None and total(lost) is not None and total(name) is None:
            net = total(gained) - total(lost)
            out[name] = {"value": net, "formula": f"{gained} − {lost}"}
    if total("Viewers") and total("Views"):
        out["Views per viewer"] = {"value": round(total("Views") / total("Viewers"), 3)}
    return out


def change(cur, prev, agg):
    """Per-day change for the comparison tables; None when it would mislead."""
    if cur is None or prev is None:
        return {"pct": None, "why": "no value to compare"}
    if agg == "mean":
        return {"diff": round(cur - prev, 4), "why": "rate or average: report the difference, not a % of a %"}
    if abs(prev) < 1e-12:
        return {"pct": None, "why": "earlier value is zero"}
    return {"pct": round((cur - prev) / prev * 100, 1)}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+")
    ap.add_argument("--platform", required=True, choices=["facebook", "instagram", "tiktok", "youtube"])
    ap.add_argument("--year", type=int, help="yearly report: list all 12 months of this year")
    ap.add_argument("--out", default="metrics.json")
    args = ap.parse_args()

    schema = load_schemas().get(args.platform)
    if not schema:
        sys.exit(f"no schema table for {args.platform} in {SCHEMAS}")
    agg_of = {f["field"]: f["agg"] for f in schema}
    volume_field = next(f["field"] for f in schema if f["agg"] == "sum")  # first sum row = main volume

    files, undated, frames = [], [], []
    for name in args.files:
        path = Path(name)
        df = read_table(path)
        mapped, unmatched, ambiguous = map_columns(df.columns, schema)
        info = {"file": path.name, "rows": len(df), "mapped": mapped,
                "unmatched": unmatched, "ambiguous": ambiguous}
        date_col = next((c for c, f in mapped.items() if agg_of[f] == "date"), None)
        if date_col is None:
            undated.append(info)
            continue
        df = df.rename(columns=mapped)
        df["Date"] = pd.to_datetime(df[mapped[date_col]] if mapped[date_col] in df else df["Date"], errors="coerce")
        bad = int(df["Date"].isna().sum())
        if bad:
            info["rows_with_unreadable_date"] = bad
        df = df.dropna(subset=["Date"])
        keep = ["Date"] + [f for f in mapped.values() if agg_of[f] != "date"]
        for f in keep[1:]:
            df[f] = to_number(df[f])
        df = df[keep].assign(_file=path.name)
        info["date_range"] = [str(df["Date"].min().date()), str(df["Date"].max().date())] if len(df) else None
        files.append(info)
        frames.append(df)

    result = {"platform": args.platform, "schemas_file": str(SCHEMAS.name), "files": files,
              "undated_files": undated, "periods": [], "comparison": None, "notes": []}

    if frames:
        data = pd.concat(frames, ignore_index=True)
        dupes = data[data.duplicated(subset=["Date"], keep=False)]
        if len(dupes):
            result["notes"].append(
                f"{dupes['Date'].nunique()} date(s) appear in more than one row or file "
                f"({', '.join(sorted(dupes['_file'].unique()))}). Rows were NOT merged or "
                "de-duplicated: reconcile the files and re-run with the right ones.")
        data["_month"] = data["Date"].dt.to_period("M")
        fields = [c for c in data.columns if c not in {"Date", "_file", "_month"}]

        for month, grp in sorted(data.groupby("_month"), key=lambda kv: kv[0]):
            days_in_month = calendar.monthrange(month.year, month.month)[1]
            present = sorted(grp["Date"].dt.day.unique())
            missing = [d for d in range(1, days_in_month + 1) if d not in present]
            metrics = {}
            for f in fields:
                col = grp[f].dropna()
                if col.empty:
                    metrics[f] = {"available": False}
                    continue
                agg = agg_of[f]
                if agg == "sum":
                    total = float(col.sum())
                    metrics[f] = {"available": True, "agg": "sum", "total": round(total, 2),
                                  "per_day": round(total / len(present), 2),
                                  "days_with_value": int(col.count())}
                    if f.lower() in UNIQUE_FIELDS:
                        metrics[f]["caution"] = ("sum of daily unique counts: people seen on "
                                                 "several days are counted more than once")
                elif agg == "last":
                    metrics[f] = {"available": True, "agg": "last",
                                  "value": float(grp.sort_values("Date")[f].dropna().iloc[-1])}
                else:
                    weights = grp.loc[col.index, volume_field] if volume_field in grp else None
                    if weights is not None and weights.notna().all() and weights.sum() > 0:
                        value, how = float((col * weights).sum() / weights.sum()), f"weighted by {volume_field}"
                    else:
                        value, how = float(col.mean()), "simple average of daily values"
                    metrics[f] = {"available": True, "agg": "mean", "value": round(value, 4), "method": how}
            derived = derive(metrics, args.platform)
            result["periods"].append({
                "period": str(month), "label": f"{calendar.month_name[month.month]} {month.year}",
                "days_in_month": days_in_month, "days_present": len(present),
                "missing_days": missing, "complete": not missing,
                "source_files": sorted(grp["_file"].unique()), "metrics": metrics,
                "derived": derived})

        periods = result["periods"]
        if args.platform == "tiktok" and "Reposts" in fields and "Shares" not in fields:
            result["notes"].append(
                "The export has Reposts but no Shares. They are different TikTok features. "
                "Ask the user where the Reposts column came from and whether shares were "
                "left out; do not report Shares as zero.")
        all_fields = sorted({f for p in periods for f in p["metrics"]})
        for f in all_fields:
            have = [p["label"] for p in periods if p["metrics"].get(f, {}).get("available")]
            lack = [p["label"] for p in periods if not p["metrics"].get(f, {}).get("available")]
            if have and lack:
                result["notes"].append(f"'{f}' is Unavailable for {', '.join(lack)} "
                                       f"(present for {', '.join(have)}). Mark it Unavailable; do not estimate.")

        # Latest period against the two before it, on the per-day rate.
        if len(periods) >= 2:
            cur, prior = periods[-1], periods[-3:-1][::-1]
            comp = {"current": cur["label"], "against": [p["label"] for p in prior], "metrics": {}}
            for f, m in cur["metrics"].items():
                if not m.get("available"):
                    continue
                rows = []
                for p in prior:
                    pm = p["metrics"].get(f, {})
                    if not pm.get("available"):
                        rows.append({"vs": p["label"], "pct": None, "why": "Unavailable in that period"})
                        continue
                    if m["agg"] == "sum":
                        c = change(m["per_day"], pm["per_day"], "sum")
                        c["basis"] = "per day"
                        c["total_pct"] = change(m["total"], pm["total"], "sum").get("pct")
                        if abs(pm["total"]) < SMALL_BASE:
                            c = {"pct": None, "why": f"earlier total {pm['total']:g} is under {SMALL_BASE}: "
                                 "show a dash and state both raw values", "raw": [pm["total"], m["total"]]}
                    else:
                        c = change(m["value"], pm["value"], "mean" if m["agg"] == "mean" else "sum")
                    rows.append({"vs": p["label"], **c})
                comp["metrics"][f] = rows
            result["comparison"] = comp

        # Daily detail for the latest period: values for a distribution chart,
        # the peak day, and a plain test of "real change or noise".
        if periods:
            last = data[data["_month"] == data["_month"].max()].sort_values("Date")
            prev = data[data["_month"] == sorted(data["_month"].unique())[-2]] if len(periods) > 1 else None
            daily = {"period": periods[-1]["label"], "dates": [str(d.date()) for d in last["Date"]], "metrics": {}}
            for f in fields:
                col = last[f]
                if agg_of[f] != "sum" or col.dropna().empty:
                    continue
                peak = col.idxmax()
                info = {"values": [None if pd.isna(v) else float(v) for v in col],
                        "median": float(col.median()),
                        "peak": {"date": str(last.loc[peak, "Date"].date()), "value": float(col[peak]),
                                 "share_of_period_pct": round(float(col[peak]) / float(col.sum()) * 100, 1),
                                 "vs_daily_average_pct": round((float(col[peak]) / float(col.mean()) - 1) * 100, 1)}}
                if prev is not None and f in prev and not prev[f].dropna().empty:
                    med = float(prev[f].median())
                    info["days_below_prior_period_median"] = {
                        "prior_median": med, "days_below": int((col < med).sum()), "days": int(col.count()),
                        "reading": "about half the days below means no real shift; most days below "
                                   "(or above) means the level moved, not just a few outlier days"}
                daily["metrics"][f] = info
            result["daily"] = daily

        if args.year:
            by_period = {p["period"]: p for p in periods}
            result["year_inventory"] = [
                {"month": f"{calendar.month_name[m]} {args.year}",
                 "status": ("complete" if by_period[k]["complete"] else
                            f"partial ({by_period[k]['days_present']}/{by_period[k]['days_in_month']} days)")
                 if (k := f"{args.year}-{m:02d}") in by_period else "Unavailable",
                 "source": ", ".join(by_period[k]["source_files"]) if k in by_period else None}
                for m in range(1, 13)]

    Path(args.out).write_text(json.dumps(result, indent=2, default=str))

    # ---- summary for the transcript ----
    print(f"Platform: {args.platform}")
    for info in files + undated:
        kind = "" if info in files else "  [no date column: read this file directly]"
        print(f"\n{info['file']} ({info['rows']} rows){kind}")
        for col, f in info["mapped"].items():
            legacy = "" if norm(col) == norm(f) else "   (label it as the export does if that is an older name)"
            print(f"  ok         {col!r} -> {f}{legacy if norm(col) in {'reach', 'accounts reached', 'impressions', 'plays'} else ''}")
        for col in info["unmatched"]:
            print(f"  UNMATCHED  {col!r}  (ask if central to the report; else note as not used)")
        for col, fs in info["ambiguous"].items():
            print(f"  AMBIGUOUS  {col!r} -> {' / '.join(fs)}  (ask which)")
    for p in result["periods"]:
        gap = "" if p["complete"] else f"  MISSING DAYS: {p['missing_days']}"
        print(f"\n{p['label']}: {p['days_present']}/{p['days_in_month']} days{gap}")
        for f, m in p["metrics"].items():
            if not m["available"]:
                print(f"  {f:28} Unavailable")
            elif m["agg"] == "sum":
                print(f"  {f:28} {m['total']:>16,.2f}   {m['per_day']:>14,.2f} / day")
            else:
                print(f"  {f:28} {m['value']:>16,.4f}   ({m.get('method', 'end of period')})")
        for name, dv in p["derived"].items():
            extra = f"   = {dv['formula']}" if "formula" in dv else ""
            print(f"  {name:44} {dv['value']:>12,.3f}{dv.get('unit', '')}{extra}")
    if result["comparison"]:
        c = result["comparison"]
        print(f"\nChange, {c['current']} (per-day basis for totals):")
        for f, rows in c["metrics"].items():
            parts = []
            for r in rows:
                if r.get("pct") is not None:
                    parts.append(f"{r['pct']:+.1f}% vs {r['vs']}")
                elif "diff" in r:
                    parts.append(f"{r['diff']:+g} vs {r['vs']}")
                else:
                    parts.append(f"— vs {r['vs']} ({r['why']})")
            print(f"  {f:28} " + "; ".join(parts))
    if result.get("daily"):
        print(f"\nDaily detail, {result['daily']['period']} (full daily values are in the JSON):")
        for f, info in result["daily"]["metrics"].items():
            pk, below = info["peak"], info.get("days_below_prior_period_median")
            line = (f"  {f:28} peak {pk['date']} = {pk['value']:,.0f} "
                    f"({pk['vs_daily_average_pct']:+.0f}% vs daily average, {pk['share_of_period_pct']}% of period)")
            if below:
                line += f"; {below['days_below']}/{below['days']} days below prior month's median day"
            print(line)
    for row in result.get("year_inventory", []):
        print(f"  {row['month']:16} {row['status']:28} {row['source'] or ''}")
    for n in result["notes"]:
        print(f"\nNOTE: {n}")
    print(f"\nWrote {args.out}")


if __name__ == "__main__":
    main()

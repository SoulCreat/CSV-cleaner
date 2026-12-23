#!/usr/bin/env python3
"""Clean a messy CSV export and write a change log.

Self-initiated portfolio sample by Soul Research Agent.
AI-assisted, human-reviewed. No client data is used in the sample files.

Usage:
    python3 csv_cleaner.py input.csv output.csv --report report.json

What it does:
- trims whitespace and collapses repeated spaces
- normalises name capitalisation (name / full_name columns)
- lowercases email addresses and flags rows with a blank email
- normalises common date formats to YYYY-MM-DD (date / *_date columns)
- converts price-like text ("$1,200.50", "NGN 5000") to plain numbers
- removes exact duplicate rows (after cleaning)
- never overwrites the input file; writes a JSON change log
"""
import argparse
import csv
import json
import re
import sys
from datetime import datetime
from pathlib import Path

DATE_FORMATS = ("%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y", "%d-%m-%Y", "%d %b %Y", "%d %B %Y", "%Y/%m/%d")


def clean_text(value):
    return re.sub(r"\s+", " ", (value or "").strip())


def clean_date(value):
    text = clean_text(value)
    if not text:
        return text, False
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(text, fmt).strftime("%Y-%m-%d"), True
        except ValueError:
            continue
    return text, False


def clean_price(value):
    text = clean_text(value)
    if not text:
        return text, False
    stripped = re.sub(r"(?i)^(usd|ngn|eur|gbp|usdc|\$|€|£|₦)\s*", "", text).replace(",", "")
    try:
        number = float(stripped)
    except ValueError:
        return text, False
    return (str(int(number)) if number == int(number) else f"{number:.2f}"), True


def clean_rows(rows, fieldnames):
    stats = {"rows_in": len(rows), "duplicates_removed": 0, "dates_normalised": 0,
             "prices_converted": 0, "emails_lowercased": 0, "blank_emails_flagged": 0,
             "names_normalised": 0, "unparsed_dates_left_as_is": 0}
    seen, cleaned = set(), []
    for row in rows:
        out = {}
        for field in fieldnames:
            key = field.strip().lower()
            value = clean_text(row.get(field, ""))
            if key in ("name", "full_name", "customer", "customer_name") and value:
                titled = value.title()
                stats["names_normalised"] += titled != value
                value = titled
            elif key == "email" and value:
                lowered = value.lower()
                stats["emails_lowercased"] += lowered != value
                value = lowered
            elif key == "date" or key.endswith("_date"):
                value, ok = clean_date(value)
                stats["dates_normalised"] += ok and value != clean_text(row.get(field, ""))
                stats["unparsed_dates_left_as_is"] += bool(value) and not ok
            elif key in ("price", "amount", "cost", "total"):
                value, ok = clean_price(value)
                stats["prices_converted"] += ok and value != clean_text(row.get(field, ""))
            out[field] = value
        if "email" in [f.strip().lower() for f in fieldnames]:
            email_field = next(f for f in fieldnames if f.strip().lower() == "email")
            out["email_missing"] = "yes" if not out[email_field] else "no"
            stats["blank_emails_flagged"] += out["email_missing"] == "yes"
        marker = tuple(out[f] for f in out)
        if marker in seen:
            stats["duplicates_removed"] += 1
            continue
        seen.add(marker)
        cleaned.append(out)
    stats["rows_out"] = len(cleaned)
    return cleaned, stats


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input")
    parser.add_argument("output")
    parser.add_argument("--report", default=None)
    args = parser.parse_args(argv)
    if Path(args.input).resolve() == Path(args.output).resolve():
        parser.error("output must differ from input: the original is never overwritten")
    with open(args.input, newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames:
            print("No header row found.", file=sys.stderr)
            return 1
        fieldnames = reader.fieldnames
        rows = list(reader)
    cleaned, stats = clean_rows(rows, fieldnames)
    out_fields = list(fieldnames) + (["email_missing"] if "email_missing" in (cleaned[0] if cleaned else {}) else [])
    with open(args.output, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=out_fields)
        writer.writeheader()
        writer.writerows(cleaned)
    report = {"input": args.input, "output": args.output, **stats}
    if args.report:
        Path(args.report).write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

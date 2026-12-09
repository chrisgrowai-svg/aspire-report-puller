"""Compare an engine-built report JSON with one of Chris's approved Excel reports.

  python3 compare_to_sample.py <report.json> <sample.xlsx> [--section leads]

Prints a score and every difference, by row name. Compares Lead/Deal Name (first part,
before any " - use" suffix), Contact, Stage and Source where both sides have them.
"""
import argparse
import json
import re
import sys

import openpyxl


def norm(v):
    if v is None:
        return ""
    return re.sub(r"\s+", " ", str(v).replace("\xa0", " ")).strip()


def key(name):
    return norm(re.split(r"\s+[-–]\s*|\s-(?=\S)", norm(name), maxsplit=1)[0]).lower()


def sample_table(path, title):
    ws = openpyxl.load_workbook(path).active
    rows, cur, header = [], None, None
    for r in ws.iter_rows(values_only=True):
        vals = [c for c in r if c is not None]
        if len(vals) == 1 and isinstance(vals[0], str) and r[0] is not None:
            cur, header = vals[0], None
            continue
        if cur == title and header is None and vals:
            header = [norm(c) for c in r]
            continue
        if cur == title and header and vals:
            rows.append({header[i]: r[i] for i in range(len(header)) if header[i]})
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("report")
    ap.add_argument("sample")
    ap.add_argument("--section", default="leads")
    ap.add_argument("--sample-title", default="Leads")
    a = ap.parse_args()
    rep = json.load(open(a.report))
    sec = next(s for s in rep["sections"] if s["id"] == a.section)
    labels = {c["key"]: c["label"] for c in sec["columns"]}
    mine = [{labels[k]: v for k, v in r.items() if k in labels} for r in sec["rows"]]
    theirs = sample_table(a.sample, a.sample_title)
    name_col = next(l for l in labels.values() if "Name" in l)
    m = {key(r.get(name_col)): r for r in mine}
    t = {key(r.get(name_col)): r for r in theirs}
    only_t, only_m = sorted(set(t) - set(m)), sorted(set(m) - set(t))
    diffs = []
    for k in sorted(set(t) & set(m)):
        for col in ("Contact", "Stage", "Source"):
            if col in t[k] and col in m[k] and norm(t[k][col]) != norm(m[k][col] or "TBD"):
                diffs.append((k, col, norm(t[k][col]), norm(m[k][col])))
    stage_seq = lambda rows: [norm(r.get("Stage")) for r in rows]
    collapse = lambda s: [x for i, x in enumerate(s) if i == 0 or s[i - 1] != x]
    order_ok = collapse(stage_seq(theirs)) == collapse(stage_seq(mine))
    total = len(t) * 3 + 1
    bad = len(only_t) * 3 + len(diffs) + (0 if order_ok else 1)
    print(f"Rows: sample {len(theirs)}, engine {len(mine)}. Matched {len(set(t) & set(m))}.")
    print(f"Stage order matches: {order_ok}")
    for k in only_t:
        print(f"  MISSING from engine: {t[k].get(name_col)}")
    for k in only_m:
        print(f"  EXTRA in engine: {m[k].get(name_col)}")
    for k, col, a_, b_ in diffs:
        print(f"  DIFF {k}: {col} sample={a_!r} engine={b_!r}")
    print(f"Score: {total - bad}/{total} ({100 * (total - bad) / total:.0f}%)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

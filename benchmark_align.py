"""Audit comparable portfolio and benchmark return periods without dropping unmatched dates silently."""
import argparse
import json
import math
import sys
from datetime import date
from decimal import Decimal, InvalidOperation

def num(x):
    if isinstance(x, bool) or x is None:
        raise ValueError("expected a finite number")
    try:
        d = Decimal(str(x))
    except (InvalidOperation, ValueError):
        raise ValueError(f"invalid number: {x!r}") from None
    if not d.is_finite():
        raise ValueError("expected a finite number")
    return d

def iso(s):
    if not isinstance(s, str):
        raise ValueError("expected ISO calendar date (YYYY-MM-DD)")
    d = date.fromisoformat(s)
    if d.isoformat() != s:
        raise ValueError("expected ISO calendar date (YYYY-MM-DD)")
    return d

def unique_keys(mapping):
    out = {}
    for k, v in mapping:
        if k in out:
            raise ValueError(f"duplicate JSON key: {k}")
        out[k] = v
    return out

from collections import Counter

def analyze(data):
    def build(rows):
        out={}
        for row in rows:
            d=iso(row["end"]); start=iso(row["start"])
            if start>=d or (start,d) in out: raise ValueError("duplicate or invalid period")
            v=num(row["return"])
            if v < -1: raise ValueError("return below -100%")
            out[(start,d)]=v
        keys=sorted(out)
        if any(a[1]>b[0] for a,b in zip(keys,keys[1:])): raise ValueError("overlapping periods")
        return out
    p,b=build(data["portfolio"]),build(data["benchmark"])
    if not p or not b:raise ValueError("nonempty series required")
    missing_b,missing_p=sorted(p.keys()-b.keys()),sorted(b.keys()-p.keys())
    periods=sorted(p.keys()&b.keys())
    def ids(ps):return [{"start":a.isoformat(),"end":b.isoformat()} for a,b in ps]
    segments=[]
    for k in periods:
        if not segments or segments[-1][-1][1]!=k[0]:segments.append([])
        segments[-1].append(k)
    def gross(rows,s):
        g=Decimal(1)
        for k in rows:g*=1+s[k]
        return g
    out=[]
    for seg in segments:
        pg,bg=gross(seg,p),gross(seg,b)
        out.append({"start":seg[0][0].isoformat(),"end":seg[-1][1].isoformat(),
                   "n_periods":len(seg),"portfolio_return":pg-1,"benchmark_return":bg-1,
                   "active_return_difference":pg-bg,
                   "relative_wealth_return":pg/bg-1 if bg else None})
    return {"matched_periods":len(periods),"unmatched_portfolio":ids(missing_b),
            "unmatched_benchmark":ids(missing_p),"segments":out,
            "fully_aligned":len(segments)==1 and not missing_b and not missing_p}

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.strip())
    p.add_argument("input", help="JSON path, or - for stdin")
    args = p.parse_args(argv)
    try:
        if args.input == "-":
            data = json.load(sys.stdin, object_pairs_hook=unique_keys)
        else:
            with open(args.input, encoding="utf-8") as f:
                data = json.load(f, object_pairs_hook=unique_keys)
        result = analyze(data)
        print(json.dumps(result, indent=2, sort_keys=True, default=str, allow_nan=False))
        return 0
    except (ValueError, KeyError, TypeError, AttributeError, IndexError, ArithmeticError, OSError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())

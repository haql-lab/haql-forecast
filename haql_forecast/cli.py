#!/usr/bin/env python3
"""haql-forecast — Decline curve analysis CLI."""
import argparse
import csv
import sys
from haql_forecast import fit_arps, fit_duong


def load_production(path: str):
    """Load production data from CSV (time, rate columns)."""
    times, rates = [], []
    with open(path) as f:
        reader = csv.DictReader(f)
        for row in reader:
            t = float(row.get("time", row.get("t", row.get("month", 0))))
            r = float(row.get("rate", row.get("q", row.get("production", 0))))
            times.append(t)
            rates.append(r)
    return times, rates


def main():
    parser = argparse.ArgumentParser(
        description="Decline curve analysis")
    parser.add_argument("data", help="CSV with time,rate columns")
    parser.add_argument("--model", "-m", default="arps",
                        choices=["arps", "duong", "all"])
    parser.add_argument("--b", type=float, default=None,
                        help="Arps b exponent (fit if not given)")
    parser.add_argument("--output", "-o", help="Output forecast CSV")
    args = parser.parse_args()

    time, rate = load_production(args.data)
    if len(time) < 3:
        print("Need at least 3 data points")
        sys.exit(1)

    print(f"Loaded {len(time)} points from {args.data}")
    print(f"  Peak rate: {max(rate):.0f}")
    print(f"  Total time: {max(time):.0f} months\n")

    if args.model in ("arps", "all"):
        b = args.b if args.b is not None else 0.0
        arps = fit_arps(rate, time, b)
        print(f"[Arps {arps.model}]")
        print(f"  qi       = {arps.qi:.0f}")
        print(f"  Di       = {arps.Di:.4f} /month")
        print(f"  D_eff    = {arps.D_eff:.1%} /year")
        print(f"  b        = {arps.b}")
        print(f"  EUR      = {arps.EUR:.0f}")
        print(f"  T_abandon = {arps.T:.0f} months\n")

    if args.model in ("duong", "all"):
        if len(time) < 5:
            print("Duong needs ≥5 points, skipping\n")
        else:
            duong = fit_duong(rate, time)
            print(f"[Duong]")
            print(f"  qi       = {duong.qi:.0f}")
            print(f"  a        = {duong.a:.4f}")
            print(f"  b        = {duong.b:.6f}")
            print(f"  EUR      = {duong.EUR:.0f}")
            print(f"  T_abandon = {duong.T:.0f} months\n")


if __name__ == "__main__":
    main()
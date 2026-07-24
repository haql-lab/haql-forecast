#!/usr/bin/env python3
"""Generate forecast plot from fitted decline curves."""
import argparse
import csv
import sys
import math

try:
    import matplotlib.pyplot as plt
    HAS_MPL = True
except ImportError:
    HAS_MPL = False

sys.path.insert(0, "..")
from haql_forecast import fit_arps, fit_duong, exponential, hyperbolic, harmonic, duong_rate


def load_production(path: str):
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
    parser = argparse.ArgumentParser()
    parser.add_argument("data", help="Production CSV")
    parser.add_argument("--b", type=float, default=None)
    parser.add_argument("--output", "-o", default="forecast.png")
    args = parser.parse_args()

    if not HAS_MPL:
        print("Install matplotlib for plotting")
        sys.exit(1)

    time, rate = load_production(args.data)
    t_max = max(time) * 3

    plt.figure(figsize=(10, 6))
    plt.scatter(time, rate, label="Actual data", color="black", s=20, zorder=5)

    # Arps
    arps = fit_arps(rate, time, b=args.b or 0.0)
    t_forecast = list(range(1, int(t_max) + 1))
    q_forecast = [hyperbolic(arps.qi, arps.Di, arps.b, t) if 0 < arps.b < 1
                  else (harmonic(arps.qi, arps.Di, t) if arps.b == 1
                        else exponential(arps.qi, arps.Di, t))
                  for t in t_forecast]
    plt.plot(t_forecast, q_forecast,
             label=f"Arps ({arps.model}, b={arps.b:.2f}, EUR={arps.EUR:.0f})",
             linewidth=2)

    # Duong
    if len(time) >= 5:
        duong = fit_duong(rate, time)
        q_duong = [duong_rate(duong.qi, duong.a, duong.b, t) for t in t_forecast]
        plt.plot(t_forecast, q_duong,
                 label=f"Duong (a={duong.a:.2f}, EUR={duong.EUR:.0f})",
                 linewidth=2, linestyle="--")

    plt.xlabel("Time (months)")
    plt.ylabel("Rate")
    plt.title("Decline Curve Analysis")
    plt.legend()
    plt.yscale("log")
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(args.output, dpi=150)
    print(f"Plot saved to {args.output}")


if __name__ == "__main__":
    main()
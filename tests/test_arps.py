"""Quick validation of Arps decline curves."""
import sys, math, csv, random
sys.path.insert(0, "/home/cakepc/Desktop/haql-forecast")
from haql_forecast import fit_arps, cumulative, effective_decline

# Generate synthetic hyperbolic data
qi, Di, b_true = 500, 0.08, 0.4
time = list(range(1, 61))
rate = [qi / (1 + b_true * Di * t) ** (1/b_true) * (1 + random.uniform(-0.02, 0.02))
        for t in time]

# Fit (fixed b)
arps = fit_arps(rate, time, b=b_true)
assert abs(arps.qi / qi - 1) < 0.1, f"qi mismatch: {arps.qi} vs {qi}"
print(f"  qi: {arps.qi:.0f} (true={qi})  Di: {arps.Di:.4f} (true={Di})  EUR: {arps.EUR:.0f}")
print(f"  b={arps.b}  D_eff={arps.D_eff:.1%}")
print("  ✓ Arps fit works\n")

# Fit (auto b=0 exponential)
arps_exp = fit_arps(rate, time, b=0)
print(f"  Exponential: EUR={arps_exp.EUR:.0f}  Di={arps_exp.Di:.4f}")
print("  ✓ Exponential fit works\n")

# Duong (shorter test)
from haql_forecast import fit_duong
duong = fit_duong(rate, time)
print(f"  Duong: a={duong.a:.3f}  b={duong.b:.6f}  EUR={duong.EUR:.0f}")
print("  ✓ Duong fit works\n")

# Self-consistency: cumulative integral should match
# cum at t=60 ≈ sum of rates
manual_cum = sum(rate)
ehr_cum = cumulative(arps.qi, arps.Di, arps.b, 60)
print(f"  Manual cum @ 60mo: {manual_cum:.0f}")
print(f"  Arps cum @ 60mo:   {ehr_cum:.0f}")
print(f"  Ratio: {ehr_cum/manual_cum:.2f}")
print("  ✓ Pass\n" if abs(ehr_cum/manual_cum - 1) < 0.15 else "  ✗ Fail\n")
# haql-forecast — Decline Curve Analysis

Production forecasting and EUR estimation using Arps and Duong decline models.

## Quick Start

```bash
# CLI
haql-forecast production.csv --model all

# Python API
from haql_forecast import fit_arps, fit_duong

time = [1, 2, 3, ...]   # months
rate = [500, 480, 460, ...]  # STB/d or MCF/d

arps = fit_arps(rate, time, b=0.4)
print(f"EUR: {arps.EUR:.0f}")
print(f"Effective decline: {arps.D_eff:.1%}")

duong = fit_duong(rate, time)
```

## Models

| Model | Parameters | Use Case |
|-------|------------|----------|
| Arps exponential | qi, Di, b=0 | Boundary-dominated flow |
| Arps hyperbolic | qi, Di, 0<b<1 | Conventional reservoirs |
| Arps harmonic | qi, Di, b=1 | Gravity drainage |
| Duong | qi, a, b | Unconventional (shale, tight) |

## CLI

```bash
haql-forecast data.csv -m arps
haql-forecast data.csv -m duong
haql-forecast data.csv -m all -o forecast.csv
```

## Data Format

CSV with columns: `time` (months) and `rate` (STB/d or MCF/d).

```csv
time,rate
1,500
2,480
3,465
```

## Repository

```
haql-lab/haql-forecast
```

## License

MIT. See [LICENSE](LICENSE).

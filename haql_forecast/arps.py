"""Arps decline curve models: exponential, hyperbolic, harmonic."""
import math
from dataclasses import dataclass
from typing import Optional


@dataclass
class ArpsResult:
    qi: float       # Initial rate (STB/d or MCF/d)
    Di: float       # Nominal decline rate (1/time)
    b: float        # Arps exponent
    D_eff: float    # Effective annual decline rate
    EUR: float      # Estimated ultimate recovery
    T: float        # Forecast horizon
    model: str      # "exponential", "hyperbolic", "harmonic"


def exponential(qi: float, Di: float, t: float) -> float:
    """Exponential decline: q = qi * exp(-Di * t)"""
    return qi * math.exp(-Di * t)


def hyperbolic(qi: float, Di: float, b: float, t: float) -> float:
    """Hyperbolic decline: q = qi / (1 + b * Di * t)^(1/b)"""
    if b <= 0:
        return exponential(qi, Di, t)
    return qi / (1.0 + b * Di * t) ** (1.0 / b)


def harmonic(qi: float, Di: float, t: float) -> float:
    """Harmonic decline: q = qi / (1 + Di * t)"""
    return qi / (1.0 + Di * t)


def cumulative(qi: float, Di: float, b: float, t: float) -> float:
    """Cumulative production to time t."""
    if b == 0:
        return qi / Di * (1 - math.exp(-Di * t))
    elif b == 1:
        return qi / Di * math.log(1 + Di * t)
    else:
        return qi / (Di * (1 - b)) * (1 - (1 + b * Di * t) ** (1 - 1.0 / b))


def effective_decline(Di: float, b: float) -> float:
    """Effective annual decline rate (decimal)."""
    if b == 0:
        return 1 - math.exp(-Di)
    if b == 1:
        return Di / (1 + Di)
    return 1 - (1 + b * Di) ** (-1.0 / b)


def fit_arps(rate: list, time: list,
             b: float = 0.0) -> ArpsResult:
    """Fit Arps decline to production data.

    For b=0 (exponential): linear regression on log(q) vs t.
    For 0<b<1 (hyperbolic): uses first point for qi, optimizes Di
    to match cumulative production.

    Args:
        rate: Production rate array (STB/d or MCF/d)
        time: Time array (months)
        b: Arps exponent (0=exponential)

    Returns fitted parameters with EUR to abandonment.
    """
    if len(rate) < 3:
        raise ValueError("Need at least 3 data points")

    qi = max(rate[0], 1.0)
    q_abandon = max(0.01 * qi, 1.0)

    if b == 0:
        # Exponential: linear regression on log(q) vs t
        n = len(rate)
        log_q = [math.log(max(r, 0.001)) for r in rate]
        sx = sum(time)
        sy = sum(log_q)
        sxy = sum(t * lq for t, lq in zip(time, log_q))
        sxx = sum(t * t for t in time)
        denom = n * sxx - sx * sx
        Di = -(n * sxy - sx * sy) / denom if abs(denom) > 1e-10 else 0.05
        if Di <= 0:
            Di = 0.05
        t_abandon = -math.log(q_abandon / qi) / Di if Di > 0 else 0
        eur = cumulative(qi, Di, 0, t_abandon)
        D_eff = effective_decline(Di, 0)
        return ArpsResult(qi=qi, Di=Di, b=0, D_eff=D_eff,
                          EUR=eur, T=t_abandon, model="exponential")

    elif b == 1:
        # Harmonic
        Di = 0.05  # default
        t_abandon = (qi / q_abandon - 1) / Di if Di > 0 else 0
        eur = cumulative(qi, Di, 1, t_abandon)
        D_eff = effective_decline(Di, 1)
        return ArpsResult(qi=qi, Di=Di, b=1, D_eff=D_eff,
                          EUR=eur, T=t_abandon, model="harmonic")

    else:
        # Hyperbolic: grid search Di to minimize rate RMSE
        def rate_rmse(Di_candidate: float) -> float:
            if Di_candidate <= 1e-6:
                return 1e10
            err = 0.0
            for t_val, q_actual in zip(time, rate):
                q_pred = hyperbolic(qi, Di_candidate, b, t_val)
                err += (q_pred - q_actual) ** 2
            return math.sqrt(err / len(rate))

        best_Di = 0.01
        best_err = rate_rmse(best_Di)
        for Di_test in [x * 0.001 for x in range(1, 1001)]:
            err = rate_rmse(Di_test)
            if err < best_err:
                best_err = err
                best_Di = Di_test

        Di = best_Di
        t_abandon = ((qi / q_abandon) ** b - 1) / (b * Di) if Di > 0 else 0
        eur = cumulative(qi, Di, b, t_abandon)
        D_eff = effective_decline(Di, b)
        return ArpsResult(qi=qi, Di=Di, b=b, D_eff=D_eff,
                          EUR=eur, T=t_abandon, model="hyperbolic")
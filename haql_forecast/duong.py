"""Duong (2011) decline model for unconventional reservoirs.

q = qi * t^(-a) * exp(b/(1-a) * (t^(1-a) - 1))
"""
import math
from dataclasses import dataclass


@dataclass
class DuongResult:
    qi: float
    a: float  # Exponent (typically 0.8-1.2)
    b: float  # Decline constant
    EUR: float
    T: float


def duong_rate(qi: float, a: float, b: float, t: float) -> float:
    """Duong rate at time t."""
    if a == 1:
        return qi * math.exp(b * math.log(t)) / t
    return qi * t ** (-a) * math.exp(b / (1 - a) * (t ** (1 - a) - 1))


def duong_cumulative(qi: float, a: float, b: float, t: float) -> float:
    """Duong cumulative production to time t."""
    if t <= 0:
        return 0.0
    # Numerical integration (simple trapezoidal)
    n = max(100, int(t * 2))
    dt = t / n
    cum = 0.0
    for i in range(n):
        t1 = i * dt
        t2 = (i + 1) * dt
        q1 = duong_rate(qi, a, b, t1 + 1e-6)  # avoid t=0 singularity
        q2 = duong_rate(qi, a, b, t2)
        cum += (q1 + q2) * dt / 2
    return cum


def fit_duong(rate: list, time: list) -> DuongResult:
    """Fit Duong decline to production data.

    Uses the log-log linearization: ln(q/t^(-a)) vs t^(1-a)-1.
    """
    if len(rate) < 5:
        raise ValueError("Duong needs at least 5 data points")

    qi = rate[0]
    # Estimate a from log-log slope in transient regime
    log_t = [math.log(max(t, 0.1)) for t in time[:min(len(time), 6)]]
    log_q = [math.log(max(r, 0.001)) for r in rate[:min(len(rate), 6)]]
    n = len(log_t)
    sx = sum(log_t)
    sy = sum(log_q)
    sxy = sum(x * y for x, y in zip(log_t, log_q))
    sxx = sum(x * x for x in log_t)
    denom = n * sxx - sx * sx
    a = -(n * sxy - sx * sy) / denom if abs(denom) > 1e-10 else 1.0
    a = max(0.5, min(1.5, a))  # clamp

    # Estimate b from linear fit of ln(q/t^(-a)) vs t^(1-a)-1
    def trans(t_val):
        if a == 1:
            return math.log(max(t_val, 0.1))
        return (t_val ** (1 - a) - 1) / (1 - a)

    x_vals = [trans(t) for t in time]
    y_vals = [math.log(max(r, 0.001)) - (-a * math.log(max(t, 0.1)))
              for r, t in zip(rate, time)]

    n2 = len(x_vals)
    sx2 = sum(x_vals)
    sy2 = sum(y_vals)
    sxy2 = sum(x * y for x, y in zip(x_vals, y_vals))
    sxx2 = sum(x * x for x in x_vals)
    denom2 = n2 * sxx2 - sx2 * sx2
    b = (n2 * sxy2 - sx2 * sy2) / denom2 if abs(denom2) > 1e-10 else -0.1

    # EUR to abandonment
    q_abandon = max(0.01 * qi, 1.0)
    t_abandon = 0
    for t_candidate in range(1, 12000):
        q = duong_rate(qi, a, b, t_candidate)
        if q < q_abandon:
            t_abandon = t_candidate
            break
    if t_abandon == 0:
        t_abandon = 1200

    eur = duong_cumulative(qi, a, b, t_abandon)

    return DuongResult(qi=qi, a=a, b=b, EUR=eur, T=t_abandon)
"""haql-forecast — Production decline curve analysis."""

from .arps import (
    ArpsResult, exponential, hyperbolic, harmonic,
    cumulative, effective_decline, fit_arps,
)
from .duong import DuongResult, duong_rate, duong_cumulative, fit_duong

__all__ = [
    "ArpsResult", "exponential", "hyperbolic", "harmonic",
    "cumulative", "effective_decline", "fit_arps",
    "DuongResult", "duong_rate", "duong_cumulative", "fit_duong",
]

__version__ = "0.1.0"
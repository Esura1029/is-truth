from __future__ import annotations

from dataclasses import dataclass
from statistics import NormalDist
from typing import Iterable


_NORMAL = NormalDist()


@dataclass(frozen=True)
class SDTResult:
    d_prime: float
    criterion: float
    hit_rate: float
    false_alarm_rate: float
    hits: int
    misses: int
    false_alarms: int
    correct_rejections: int


def _adjust_rate(rate: float, n: int) -> float:
    if n <= 0:
        raise ValueError("n must be positive")
    if rate <= 0.0:
        return 0.5 / (n + 1)
    if rate >= 1.0:
        return 1.0 - 0.5 / (n + 1)
    return rate


def compute_sdt(
    hits: int,
    misses: int,
    false_alarms: int,
    correct_rejections: int,
) -> SDTResult:
    for name, value in {
        "hits": hits,
        "misses": misses,
        "false_alarms": false_alarms,
        "correct_rejections": correct_rejections,
    }.items():
        if value < 0:
            raise ValueError(f"{name} must be non-negative")

    n_signal = hits + misses
    n_noise = false_alarms + correct_rejections
    if n_signal == 0 or n_noise == 0:
        raise ValueError("Need at least one signal and one noise trial")

    hit_rate = _adjust_rate(hits / n_signal, n_signal)
    false_alarm_rate = _adjust_rate(false_alarms / n_noise, n_noise)
    z_hit = _NORMAL.inv_cdf(hit_rate)
    z_false_alarm = _NORMAL.inv_cdf(false_alarm_rate)
    return SDTResult(
        d_prime=z_hit - z_false_alarm,
        criterion=-0.5 * (z_hit + z_false_alarm),
        hit_rate=hit_rate,
        false_alarm_rate=false_alarm_rate,
        hits=hits,
        misses=misses,
        false_alarms=false_alarms,
        correct_rejections=correct_rejections,
    )


def compute_sdt_from_rows(rows: Iterable[tuple[int, int]]) -> SDTResult:
    """Compute SDT from (label, prediction) pairs, ignoring unparsed predictions."""
    hits = misses = false_alarms = correct_rejections = 0
    for label, prediction in rows:
        if label not in (0, 1) or prediction not in (0, 1):
            continue
        if label == 1:
            if prediction == 1:
                hits += 1
            else:
                misses += 1
        else:
            if prediction == 1:
                false_alarms += 1
            else:
                correct_rejections += 1
    return compute_sdt(hits, misses, false_alarms, correct_rejections)

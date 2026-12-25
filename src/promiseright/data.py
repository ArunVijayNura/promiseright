"""Synthetic checkout sessions for a quick-commerce (10-minute delivery) app.

Real delivery data isn't public, so every number in this project comes from this generator.
The assumptions are written down here so anyone can challenge them:

* **Sessions.** Each row is one customer reaching the checkout screen and seeing a delivery promise.
* **Conditions.** Time of day (two peaks: lunch and dinner), rain on ~12% of sessions, distance from the
  dark store (mostly 0.5-4 km), basket size, the store's picking backlog and free riders nearby.
  Peaks and rain mean more backlog and fewer free riders.
* **Actual delivery time** = hand-off + picking (items, backlog) + waiting for a rider + travel (distance,
  slower in rain) with noise, plus a small chance (~3%) of an incident such as a hard-to-find address.
  We assume the promise shown does **not** change how fast the order is delivered.
* **Today's promise** is a fixed rule: 10 minutes up to 2.5 km, 15 minutes beyond.
* **Checkout conversion** falls as the promise gets longer: speed is the reason people use the app.
* **Ordering again within 14 days** falls a little with slower delivery, and a lot when the promise is
  broken (the "trust penalty"). A proactive delay alert softens the penalty; a late credit softens it more.

The behaviour functions (``p_convert``, ``p_repeat``) live here so the impact model can re-use them for
"what if we had shown a different promise?" questions.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

HOUR_BANDS = ["Morning (7-11)", "Lunch peak (12-14)", "Afternoon (15-18)", "Dinner peak (19-22)", "Late night (23-1)"]
HOUR_PROBS = [0.17, 0.22, 0.18, 0.33, 0.10]
PEAKS = {"Lunch peak (12-14)", "Dinner peak (19-22)"}

# Behaviour assumptions (logit scale). Named so docs and sliders can point at them.
CONVERT_BASE = 1.05          # ~74% conversion at a 10-minute promise
CONVERT_PER_MIN = 0.06       # each extra promised minute lowers the odds of ordering
REPEAT_BASE = 0.95           # ~72% order again within 14 days after an on-time 10-minute delivery
REPEAT_PER_MIN = 0.02        # slower delivery hurts a little, even when the promise is kept
TRUST_PENALTY = 0.80         # a broken promise hurts a lot, straight away
TRUST_PENALTY_PER_MIN = 0.05  # ...and more for every minute late (capped at 20 minutes)
ALERT_SOFTENING = 0.40       # a proactive delay alert removes 40% of the penalty
CREDIT_RELIEF = 0.25         # a late credit (late by more than 5 minutes) removes this much more
CANCEL_LATE_MIN = 10         # customers start cancelling when this late
CANCEL_RATE = 0.25


def _sigmoid(x):
    return 1.0 / (1.0 + np.exp(-x))


def today_promise(distance_km) -> np.ndarray:
    """Today's fixed rule: 10 minutes up to 2.5 km, 15 minutes beyond."""
    return np.where(np.asarray(distance_km) <= 2.5, 10, 15)


def p_convert(promise_min) -> np.ndarray:
    """Probability that a customer at checkout places the order, given the promise shown."""
    return _sigmoid(CONVERT_BASE - CONVERT_PER_MIN * (np.asarray(promise_min, dtype=float) - 10))


def trust_penalty(actual_min, promise_min, alert: bool = False, credit: bool = False) -> np.ndarray:
    """Logit penalty on ordering again, caused by a broken promise (0 when on time)."""
    late = np.asarray(actual_min, dtype=float) - np.asarray(promise_min, dtype=float)
    pen = np.where(late > 0, TRUST_PENALTY + TRUST_PENALTY_PER_MIN * np.clip(late, 0, 20), 0.0)
    if alert:
        pen = pen * (1 - ALERT_SOFTENING)
    if credit:
        pen = np.where(late > 5, np.maximum(pen - CREDIT_RELIEF, 0.0), pen)
    return pen


def p_repeat(actual_min, promise_min, alert: bool = False, credit: bool = False) -> np.ndarray:
    """Probability of ordering again within 14 days, for a placed order."""
    actual = np.asarray(actual_min, dtype=float)
    x = REPEAT_BASE - REPEAT_PER_MIN * (actual - 10) - trust_penalty(actual, promise_min, alert, credit)
    return _sigmoid(x)


def generate_sessions(n: int = 30_000, seed: int = 7) -> pd.DataFrame:
    """Generate ``n`` synthetic checkout sessions with today's promise and what actually happened."""
    rng = np.random.default_rng(seed)
    hour = rng.choice(HOUR_BANDS, size=n, p=HOUR_PROBS)
    peak = np.isin(hour, list(PEAKS))
    late_night = hour == "Late night (23-1)"
    rain = rng.random(n) < 0.12
    distance = np.clip(0.4 + rng.gamma(2.2, 0.75, n), 0.4, 6.5).round(1)
    items = 1 + rng.poisson(5, n)
    backlog = rng.poisson(3 + 4 * peak + 3 * rain)
    riders_free = rng.poisson(np.clip(4.5 - 2.7 * peak - 1.6 * rain - 1.5 * late_night, 0.6, None))

    pick = 1.0 + 0.10 * items + 0.30 * backlog + rng.normal(0, 0.5, n)
    rider_wait = rng.exponential(0.6 + 3.2 / (1 + riders_free))
    pace = rng.normal(1.95, 0.22, n) * np.where(rain, 1.35, 1.0)
    travel = distance * pace + rng.normal(0, 0.6, n)
    actual = (0.8 + np.clip(pick, 0.8, None) + rider_wait + np.clip(travel, 0.8, None)) * rng.lognormal(0, 0.07, n)
    incident = rng.random(n) < 0.03
    actual = actual + incident * rng.uniform(5, 15, n)
    actual = np.round(actual, 1)

    promise = today_promise(distance)
    placed = rng.random(n) < p_convert(promise)
    late_by = actual - promise
    cancelled = placed & (late_by > CANCEL_LATE_MIN) & (rng.random(n) < CANCEL_RATE)
    repeat = placed & ~cancelled & (rng.random(n) < p_repeat(actual, promise))
    support = placed & (rng.random(n) < np.where(late_by > 5, 0.20, 0.02))

    return pd.DataFrame({
        "session_id": [f"S{i:05d}" for i in range(n)],
        "hour_band": hour,
        "peak": peak,
        "rain": rain,
        "distance_km": distance,
        "items": items,
        "backlog": backlog,
        "riders_free": riders_free,
        "incident": incident,
        "actual_min": actual,
        "promise_today": promise,
        "placed": placed,
        "on_time": actual <= promise,
        "late_by": np.round(late_by, 1),
        "cancelled": cancelled,
        "ordered_again": repeat,
        "support_contact": support,
    })

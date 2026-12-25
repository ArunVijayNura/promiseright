"""The promise engine: predict a delivery-time range and choose a promise the app can keep.

Deliberately simple and explainable: a linear model on log(delivery minutes) using conditions the app
knows at checkout, plus the spread of past errors. The promise at confidence ``q`` is the minute by which
``q`` of similar orders arrived. Simple enough for ops and support to understand, and easy to replace with
a stronger model later without changing the product.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

MIN_PROMISE = 8     # never promise less than this, however close the customer is
MAX_PROMISE = 45    # above this, the store should go into "busy" mode instead of promising
RANGE_WIDTH = 4     # show a range ("13–17 min") when the likely and safe promises are this far apart

# A plain order used as the starting point when explaining a promise.
REFERENCE = {"distance_km": 2.0, "items": 6, "backlog": 3, "riders_free": 4, "rain": False, "peak": False,
             "hour_band": "Afternoon (15-18)"}

FACTOR_LABEL = {"distance_km": "Distance", "items": "Basket size", "backlog": "Store backlog",
                "riders_free": "Free riders nearby", "rain": "Rain", "hour_band": "Time of day"}


def _features(df: pd.DataFrame) -> np.ndarray:
    rain = np.asarray(df["rain"], dtype=float)
    dist = np.asarray(df["distance_km"], dtype=float)
    hour = np.asarray(df["hour_band"])
    return np.column_stack([
        np.ones(len(df)),
        np.asarray(df["items"], dtype=float),
        np.asarray(df["backlog"], dtype=float),
        1.0 / (1.0 + np.asarray(df["riders_free"], dtype=float)),
        dist,
        dist * rain,
        rain,
        np.isin(hour, ["Lunch peak (12-14)", "Dinner peak (19-22)"]).astype(float),
        (hour == "Late night (23-1)").astype(float),
    ])


@dataclass
class EtaModel:
    coef: np.ndarray
    residuals: np.ndarray  # sorted log-scale errors from the training orders

    def median_minutes(self, df: pd.DataFrame) -> np.ndarray:
        return np.exp(_features(df) @ self.coef + np.quantile(self.residuals, 0.5))

    def quantile_minutes(self, df: pd.DataFrame, q: float) -> np.ndarray:
        if not 0 < q < 1:
            raise ValueError("q must be between 0 and 1")
        return np.exp(_features(df) @ self.coef + np.quantile(self.residuals, q))

    def promise(self, df: pd.DataFrame, q: float = 0.8) -> np.ndarray:
        """Whole-minute promise that ``q`` of similar orders would meet, within the product limits."""
        return np.clip(np.ceil(self.quantile_minutes(df, q)), MIN_PROMISE, MAX_PROMISE).astype(int)

    def likely(self, df: pd.DataFrame) -> np.ndarray:
        """The 'most likely' end of the range (median, rounded)."""
        return np.clip(np.round(self.median_minutes(df)), MIN_PROMISE - 2, MAX_PROMISE).astype(int)


def fit(df: pd.DataFrame) -> EtaModel:
    """Fit on past orders (log-linear least squares) and keep the error spread for quantiles."""
    x = _features(df)
    y = np.log(np.asarray(df["actual_min"], dtype=float))
    coef, *_ = np.linalg.lstsq(x, y, rcond=None)
    return EtaModel(coef=coef, residuals=np.sort(y - x @ coef))


def train_test(df: pd.DataFrame, seed: int = 11) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Half the sessions train the model ('last month'), half are used to judge it ('this month')."""
    mask = np.random.default_rng(seed).random(len(df)) < 0.5
    return df[mask], df[~mask]


def calibration(model: EtaModel, df: pd.DataFrame, qs=(0.5, 0.7, 0.8, 0.9, 0.95)) -> pd.DataFrame:
    """Share of orders that actually arrived within the promise, for each confidence level."""
    rows = []
    for q in qs:
        p = model.promise(df, q)
        rows.append({"Confidence": f"{q:.0%}", "Target": q, "Arrived within promise": float(np.mean(df["actual_min"] <= p)),
                     "Average promise (min)": float(np.mean(p))})
    return pd.DataFrame(rows)


def display_text(model: EtaModel, row: pd.Series | dict, q: float = 0.8) -> str:
    """What the customer sees at checkout: one number, or a range when the order is uncertain."""
    frame = pd.DataFrame([dict(row)])
    hi = int(model.promise(frame, q)[0])
    lo = int(model.likely(frame)[0])
    if hi >= MAX_PROMISE:
        return "Store is very busy: about 45+ min"
    if hi - lo >= RANGE_WIDTH:
        return f"{lo}\u2013{hi} min"
    return f"{hi} min"


def explain(model: EtaModel, row: pd.Series | dict) -> pd.DataFrame:
    """Minutes each condition adds to the likely delivery time, compared with a plain reference order.

    Factors are switched from the reference to this order's value one at a time, in a fixed order, so the
    contributions add up exactly to the difference between the two predictions.
    """
    current = dict(REFERENCE)
    base = float(model.median_minutes(pd.DataFrame([current]))[0])
    rows, prev = [], base
    for key in ["distance_km", "items", "backlog", "riders_free", "rain", "hour_band"]:
        current[key] = row[key]
        current["peak"] = current["hour_band"] in ("Lunch peak (12-14)", "Dinner peak (19-22)")
        now = float(model.median_minutes(pd.DataFrame([current]))[0])
        rows.append({"Factor": FACTOR_LABEL[key], "Minutes added": round(now - prev, 1)})
        prev = now
    out = pd.DataFrame(rows)
    out.attrs["reference_minutes"] = round(base, 1)
    out.attrs["likely_minutes"] = round(prev, 1)
    return out


"""Where promises break today, and what changes per 100 checkout sessions under PromiseRight.

The what-if model re-uses the behaviour functions in ``data.py``. It uses **expected values** (probabilities,
not coin flips), so moving a slider gives a smooth, repeatable answer. It assumes the promise shown changes
whether people order and how they feel, but not how fast the order is delivered.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from . import data as d
from .eta import EtaModel

# Planning assumptions for the levers (each is a slider in the prototype).
ALERT_COVERAGE = 0.80      # share of late orders the app can spot early enough to warn the customer
ALERT_CANCEL_CUT = 0.30    # warned customers cancel 30% less often
SUPPORT_LATE = 0.20        # chance a customer contacts support when more than 5 minutes late
SUPPORT_LATE_ALERTED = 0.12
SUPPORT_OTHER = 0.02
CREDIT_INR = 25            # credit given automatically when more than 5 minutes late


@dataclass
class Levers:
    confidence: float = 0.80   # A: promise that this share of similar orders would meet
    alert: bool = True         # B: proactive delay alert with a new time
    alert_coverage: float = ALERT_COVERAGE
    credit: bool = True        # C: automatic credit when more than 5 minutes late
    credit_inr: int = CREDIT_INR


def evaluate(df: pd.DataFrame, promise, alert: bool = False, alert_coverage: float = ALERT_COVERAGE,
             credit: bool = False, credit_inr: int = CREDIT_INR) -> dict:
    """Expected outcomes per 100 checkout sessions for a given promise (array, one per session)."""
    promise = np.asarray(promise, dtype=float)
    actual = df["actual_min"].to_numpy(dtype=float)
    late = actual - promise
    conv = d.p_convert(promise)
    cov = alert_coverage if alert else 0.0
    cancel = np.where(late > d.CANCEL_LATE_MIN, d.CANCEL_RATE * (1 - cov * ALERT_CANCEL_CUT), 0.0)
    repeat = cov * d.p_repeat(actual, promise, True, credit) + (1 - cov) * d.p_repeat(actual, promise, False, credit)
    support = np.where(late > 5, cov * SUPPORT_LATE_ALERTED + (1 - cov) * SUPPORT_LATE, SUPPORT_OTHER)
    placed = conv.mean()
    return {
        "placed": 100 * placed,
        "kept": 100 * float(np.mean(conv * (late <= 0))),
        "on_time_rate": float(np.mean(conv * (late <= 0)) / placed),
        "returning": 100 * float(np.mean(conv * (1 - cancel) * repeat)),
        "cancelled": 100 * float(np.mean(conv * cancel)),
        "support_per_100_orders": 100 * float(np.mean(conv * support) / placed),
        "credit_cost": float(np.mean(conv * (late > 5)) * 100 * credit_inr) if credit else 0.0,
        "avg_promise": float(promise.mean()),
        "late_5_plus": 100 * float(np.mean(conv * (late > 5))),
    }


def today(df: pd.DataFrame) -> dict:
    return evaluate(df, df["promise_today"].to_numpy())


def projected(df: pd.DataFrame, model: EtaModel, lv: Levers) -> dict:
    return evaluate(df, model.promise(df, lv.confidence), lv.alert, lv.alert_coverage, lv.credit, lv.credit_inr)


def lever_steps(df: pd.DataFrame, model: EtaModel, lv: Levers) -> pd.DataFrame:
    """Add the levers one at a time and show what each adds per 100 checkout sessions."""
    p = model.promise(df, lv.confidence)
    steps = [("Today: fixed 10 / 15 min", today(df)),
             ("A · Promise we can keep", evaluate(df, p)),
             ("B · Proactive delay alert", evaluate(df, p, lv.alert, lv.alert_coverage)),
             ("C · Automatic late credit", evaluate(df, p, lv.alert, lv.alert_coverage, lv.credit, lv.credit_inr))]
    rows, prev = [], None
    for name, m in steps:
        if prev is not None:
            rows.append({"Lever": name, "Orders placed": m["placed"] - prev["placed"], "Kept promises": m["kept"] - prev["kept"],
                         "Returning customers": m["returning"] - prev["returning"]})
        prev = m
    return pd.DataFrame(rows)


def confidence_curve(df: pd.DataFrame, model: EtaModel, lv: Levers, qs=None) -> pd.DataFrame:
    """The sweet-spot chart: how orders, kept promises and returning customers move with promise confidence."""
    qs = qs if qs is not None else np.round(np.arange(0.50, 0.981, 0.02), 2)
    rows = []
    for q in qs:
        m = evaluate(df, model.promise(df, q), lv.alert, lv.alert_coverage, lv.credit, lv.credit_inr)
        rows.append({"Confidence": q, "Orders placed": m["placed"], "Kept promises": m["kept"],
                     "Returning customers": m["returning"], "Average promise (min)": m["avg_promise"]})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- discovery views (realised synthetic data)

def broken_rate_by(df: pd.DataFrame, col: str) -> pd.Series:
    """Share of placed orders that broke today's promise, by a column."""
    placed = df[df["placed"]]
    return 1 - placed.groupby(col)["on_time"].mean()


def risk_segment(df: pd.DataFrame) -> pd.Series:
    """Label each session by the two conditions that drive most broken promises."""
    return np.select([df["peak"] & df["rain"], df["rain"], df["peak"]], ["Peak + rain", "Rain", "Peak hour"], "Calm")


def concentration(df: pd.DataFrame) -> pd.DataFrame:
    """Share of sessions vs share of broken promises, by risk segment."""
    placed = df[df["placed"]].assign(Segment=lambda x: risk_segment(x))
    broken = placed[~placed["on_time"]]
    out = pd.DataFrame({"Share of orders": placed["Segment"].value_counts(normalize=True),
                        "Share of broken promises": broken["Segment"].value_counts(normalize=True)})
    out["Broken-promise rate"] = 1 - placed.groupby("Segment")["on_time"].mean()
    return out.reindex(["Calm", "Peak hour", "Rain", "Peak + rain"]).fillna(0.0)


def experience_bucket(late_by) -> np.ndarray:
    late_by = np.asarray(late_by, dtype=float)
    return np.select([late_by <= -3, late_by <= 0, late_by <= 5, late_by <= 10],
                     ["Early by 3+ min", "On time", "Late 1-5 min", "Late 5-10 min"], "Late 10+ min")


EXPERIENCE_ORDER = ["Early by 3+ min", "On time", "Late 1-5 min", "Late 5-10 min", "Late 10+ min"]


def repeat_by_experience(df: pd.DataFrame) -> pd.DataFrame:
    """Ordered again within 14 days, by how the delivery compared with the promise (placed, not cancelled)."""
    done = df[df["placed"] & ~df["cancelled"]].assign(Experience=lambda x: experience_bucket(x["late_by"]))
    g = done.groupby("Experience").agg(Orders=("session_id", "size"), Rate=("ordered_again", "mean"),
                                       Minutes=("actual_min", "median"))
    return g.reindex(EXPERIENCE_ORDER).reset_index()


def slow_kept_vs_fast_broken(df: pd.DataFrame) -> dict:
    """The key comparison: a 14-17 minute delivery that kept its promise vs one that broke a 10-minute promise."""
    done = df[df["placed"] & ~df["cancelled"]]
    slow_kept = done[(done["actual_min"].between(14, 17)) & done["on_time"]]
    fast_broken = done[(done["actual_min"].between(11, 14)) & ~done["on_time"]]
    return {"slow_kept_rate": float(slow_kept["ordered_again"].mean()), "slow_kept_n": len(slow_kept),
            "slow_kept_minutes": float(slow_kept["actual_min"].median()),
            "fast_broken_rate": float(fast_broken["ordered_again"].mean()), "fast_broken_n": len(fast_broken),
            "fast_broken_minutes": float(fast_broken["actual_min"].median())}

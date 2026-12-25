import numpy as np
import pandas as pd
import pytest

from promiseright import data as d
from promiseright.eta import MAX_PROMISE, MIN_PROMISE, calibration, display_text, explain, fit, train_test
from promiseright.experiment import sample_size_per_arm, weeks_to_run
from promiseright.impact import (
    Levers,
    concentration,
    confidence_curve,
    evaluate,
    lever_steps,
    projected,
    repeat_by_experience,
    today,
)


@pytest.fixture(scope="module")
def setup():
    df = d.generate_sessions(n=12_000, seed=3)
    train, test = train_test(df)
    return df, train, test, fit(train)


def test_generator_is_repeatable_and_realistic(setup):
    df = setup[0]
    again = d.generate_sessions(n=12_000, seed=3)
    pd.testing.assert_frame_equal(df, again)
    assert 0.65 < df["placed"].mean() < 0.80
    assert 0.20 < 1 - df[df["placed"]]["on_time"].mean() < 0.40   # today's rule breaks a real share of promises
    assert df["actual_min"].min() > 2


def test_today_rule_is_fixed_10_or_15():
    assert list(d.today_promise([0.5, 2.5, 2.6, 6.0])) == [10, 10, 15, 15]


def test_longer_promises_lower_conversion():
    conv = d.p_convert([8, 10, 15, 20])
    assert np.all(np.diff(conv) < 0)


def test_broken_promise_hurts_more_than_slow_kept_one():
    slow_kept = d.p_repeat(actual_min=16, promise_min=17)
    fast_broken = d.p_repeat(actual_min=12, promise_min=10)
    assert slow_kept > fast_broken + 0.1


def test_alert_and_credit_soften_the_penalty():
    plain = d.p_repeat(20, 10)
    assert d.p_repeat(20, 10, alert=True) > plain
    assert d.p_repeat(20, 10, alert=True, credit=True) > d.p_repeat(20, 10, alert=True)
    assert d.p_repeat(9, 10, alert=True, credit=True) == d.p_repeat(9, 10)  # on time: nothing changes


def test_promise_is_calibrated_on_unseen_orders(setup):
    _, _, test, model = setup
    cal = calibration(model, test, qs=(0.8, 0.9))
    for _, row in cal.iterrows():
        # rounding up and the 8-minute floor push it slightly above target, never below
        assert row["Target"] - 0.01 <= row["Arrived within promise"] <= row["Target"] + 0.07


def test_promise_respects_product_limits(setup):
    _, _, test, model = setup
    p = model.promise(test, 0.8)
    assert p.min() >= MIN_PROMISE and p.max() <= MAX_PROMISE
    assert np.all(model.promise(test, 0.9) >= p)


def test_risky_order_gets_longer_promise_and_a_range(setup):
    model = setup[3]
    calm = dict(hour_band="Afternoon (15-18)", rain=False, distance_km=1.2, items=5, backlog=2, riders_free=5, peak=False)
    storm = dict(hour_band="Dinner peak (19-22)", rain=True, distance_km=2.2, items=8, backlog=11, riders_free=1, peak=True)
    frame = pd.DataFrame([calm, storm])
    p = model.promise(frame, 0.8)
    assert p[1] > p[0] + 4
    assert "\u2013" in display_text(model, storm)
    assert display_text(model, calm).endswith(" min") and "\u2013" not in display_text(model, calm)


def test_explanation_adds_up(setup):
    model = setup[3]
    order = dict(hour_band="Dinner peak (19-22)", rain=True, distance_km=3.0, items=12, backlog=9, riders_free=1)
    ex = explain(model, order)
    total = ex["Minutes added"].sum()
    assert total == pytest.approx(ex.attrs["likely_minutes"] - ex.attrs["reference_minutes"], abs=0.35)
    assert ex.set_index("Factor").loc["Rain", "Minutes added"] > 0


def test_broken_promises_concentrate_in_peak_and_rain(setup):
    conc = concentration(setup[0])
    assert conc.loc["Calm", "Share of broken promises"] < conc.loc["Calm", "Share of orders"]
    assert conc.loc["Peak + rain", "Broken-promise rate"] > 2 * conc.loc["Calm", "Broken-promise rate"]


def test_repeat_rate_falls_off_a_cliff_when_late(setup):
    rep = repeat_by_experience(setup[0]).set_index("Experience")
    assert rep.loc["On time", "Rate"] - rep.loc["Late 1-5 min", "Rate"] > 0.12


def test_default_plan_trades_a_few_orders_for_more_returning_customers(setup):
    _, _, test, model = setup
    base, proj = today(test), projected(test, model, Levers())
    assert proj["placed"] < base["placed"]            # deliberate: longer promises at peak
    assert proj["on_time_rate"] > base["on_time_rate"] + 0.10
    assert proj["returning"] > base["returning"] * 1.03
    steps = lever_steps(test, model, Levers())
    assert steps["Returning customers"].sum() == pytest.approx(proj["returning"] - base["returning"])


def test_padding_everything_is_not_the_answer(setup):
    _, _, test, model = setup
    curve = confidence_curve(test, model, Levers(), qs=[0.6, 0.8, 0.98]).set_index("Confidence")
    assert curve.loc[0.98, "Returning customers"] < curve.loc[0.8, "Returning customers"]
    assert curve.loc[0.98, "Orders placed"] < curve.loc[0.6, "Orders placed"] - 5


def test_credit_cost_only_when_credit_on(setup):
    _, _, test, model = setup
    p = model.promise(test, 0.8)
    assert evaluate(test, p)["credit_cost"] == 0
    assert evaluate(test, p, credit=True, credit_inr=25)["credit_cost"] > 0


def test_sample_size_matches_textbook_and_validates():
    assert sample_size_per_arm(0.10, 0.20) == 3841   # 10% -> 12%, alpha 0.05, power 0.8
    assert sample_size_per_arm(0.47, -0.04) > 0
    assert weeks_to_run(10_000, 5_000) == 4
    with pytest.raises(ValueError):
        sample_size_per_arm(0.0, 0.1)
    with pytest.raises(ValueError):
        weeks_to_run(100, 0)

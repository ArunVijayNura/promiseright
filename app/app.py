"""PromiseRight prototype: delivery promises a quick-commerce app can keep.

    streamlit run app/app.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import plotly.express as px  # noqa: E402
import plotly.graph_objects as go  # noqa: E402
import streamlit as st  # noqa: E402

from promiseright.data import HOUR_BANDS, PEAKS, generate_sessions, today_promise  # noqa: E402
from promiseright.eta import calibration, display_text, explain, fit, train_test  # noqa: E402
from promiseright.experiment import sample_size_per_arm, weeks_to_run  # noqa: E402
from promiseright.impact import (  # noqa: E402
    Levers,
    concentration,
    confidence_curve,
    lever_steps,
    projected,
    repeat_by_experience,
    slow_kept_vs_fast_broken,
    today,
)

GREEN, AMBER, RED, GREY, INK = "#0C8A5B", "#F0A202", "#D64545", "#B9C2BE", "#24433A"

st.set_page_config(page_title="PromiseRight · Delivery promises we can keep", page_icon="⏱️", layout="wide")


@st.cache_data(show_spinner="Generating synthetic checkout sessions…")
def load():
    df = generate_sessions()
    train, test = train_test(df)
    return df, train, test


@st.cache_resource
def model_for(_train: pd.DataFrame):
    return fit(_train)


df, train, test = load()
model = model_for(train)
base = today(test)
proj_default = projected(test, model, Levers())

st.sidebar.header("About")
st.sidebar.write("A prototype from a PM case study: show a delivery time the app can **keep**, warn people early when it "
                 "slips, and grow **returning customers**, not just on-time stats.")
st.sidebar.caption("All data is synthetic. An independent case study about quick-commerce apps in general, not affiliated "
                   "with any company.")
st.sidebar.divider()
st.sidebar.markdown("[📄 Read the PM case study](https://github.com/ArunVijayNura/promiseright#readme)")

st.title("⏱️ PromiseRight · Delivery promises we can keep")
st.caption("Prototype from a PM case study · synthetic data · a 10-minute grocery delivery app")

k1, k2, k3, k4 = st.columns(4)
k1.metric("Checkout sessions (sample)", f"{len(df):,}")
k2.metric("Orders placed", f"{base['placed']:.1f}%", help="Share of checkout sessions that turn into an order.")
k3.metric("Promises broken today", f"{1 - base['on_time_rate']:.0%}",
          help="Share of placed orders that arrived after the time shown at checkout.")
k4.metric("North star: returning customers", f"{base['returning']:.1f} per 100",
          help="Per 100 checkout sessions: placed an order, did not cancel, and ordered again within 14 days.")

t_engine, t_break, t_whatif, t_exp = st.tabs(["🎯 Promise engine", "📉 Where promises break", "🎚️ What-if impact",
                                               "🧪 Experiment planner"])

# ---------------------------------------------------------------- Promise engine
SCENARIOS = {
    "Calm afternoon, close by": dict(hour_band="Afternoon (15-18)", rain=False, distance_km=1.2, items=5, backlog=2, riders_free=5),
    "Dinner rush in the rain": dict(hour_band="Dinner peak (19-22)", rain=True, distance_km=2.2, items=8, backlog=11, riders_free=1),
    "Far away, quiet store": dict(hour_band="Morning (7-11)", rain=False, distance_km=3.4, items=4, backlog=1, riders_free=5),
    "Lunch peak, no riders free": dict(hour_band="Lunch peak (12-14)", rain=False, distance_km=1.8, items=6, backlog=8, riders_free=0),
    "Big basket, late night": dict(hour_band="Late night (23-1)", rain=False, distance_km=2.0, items=16, backlog=2, riders_free=2),
}


def apply_scenario():
    for k, v in SCENARIOS[st.session_state["scenario"]].items():
        st.session_state[f"o_{k}"] = v


if "o_hour_band" not in st.session_state:
    st.session_state["scenario"] = "Dinner rush in the rain"
    apply_scenario()


def chance_within(order: dict, minutes: float) -> float:
    """Share of past errors that would still land within ``minutes`` for this order."""
    med = np.log(model.median_minutes(pd.DataFrame([order]))[0]) - np.quantile(model.residuals, 0.5)
    return float(np.mean(med + model.residuals <= np.log(minutes)))


with t_engine:
    st.write("Pick a situation or build your own order. See what the app promises **today**, what PromiseRight would promise, "
             "and why.")
    left, right = st.columns([2, 3], gap="large")
    with left:
        st.selectbox("Start from a situation", list(SCENARIOS), key="scenario", on_change=apply_scenario)
        st.selectbox("Time of day", HOUR_BANDS, key="o_hour_band")
        st.toggle("Raining", key="o_rain")
        st.slider("Distance from the store (km)", 0.4, 6.0, step=0.1, format="%.1f", key="o_distance_km")
        st.slider("Items in the basket", 1, 25, key="o_items")
        st.slider("Orders waiting to be picked at the store", 0, 20, key="o_backlog")
        st.slider("Free riders near the store", 0, 10, key="o_riders_free")
    order = {k[2:]: st.session_state[k] for k in st.session_state if str(k).startswith("o_")}
    order["peak"] = order["hour_band"] in PEAKS
    old = int(today_promise([order["distance_km"]])[0])
    new_text = display_text(model, order, 0.8)
    new = int(model.promise(pd.DataFrame([order]), 0.8)[0])
    likely = float(model.median_minutes(pd.DataFrame([order]))[0])
    with right:
        a, b = st.columns(2)
        with a:
            st.markdown("**Today's checkout**")
            p_old = chance_within(order, old)
            box = st.success if p_old >= 0.75 else (st.warning if p_old >= 0.5 else st.error)
            box(f"### 🛵 Arriving in {old} min\nChance we keep it: **{p_old:.0%}**")
        with b:
            st.markdown("**With PromiseRight**")
            p_new = chance_within(order, new)
            st.success(f"### 🛵 Arriving in {new_text}\nChance we keep it: **{p_new:.0%}**")
        st.caption(f"Most likely delivery time: **{likely:.0f} min**. PromiseRight promises the minute that 80% of similar past "
                   "orders beat, and shows a range when the order is uncertain.")
        ex = explain(model, order)
        ex["Direction"] = np.where(ex["Minutes added"] >= 0, "Adds time", "Saves time")
        fig = px.bar(ex, x="Minutes added", y="Factor", orientation="h", color="Direction", height=270,
                     text=ex["Minutes added"].map("{:+.1f}".format), color_discrete_map={"Adds time": AMBER, "Saves time": GREEN})
        fig.update_layout(margin=dict(t=30, b=10, l=10, r=10), yaxis=dict(title="", autorange="reversed"), showlegend=False,
                          title=dict(text=f"Why: starting from a plain order ({ex.attrs['reference_minutes']:.0f} min likely)",
                                     font=dict(size=14)))
        fig.add_vline(x=0, line_color="#999")
        st.plotly_chart(fig, use_container_width=True)
        st.info("📱 **If it still slips**, one alert goes out as soon as the delay is spotted, before the promise passes: "
                f"“Running about 4 minutes late because of heavy demand near you. New time: {new + 4} min. If it's more than "
                "5 minutes late, ₹25 goes to your wallet automatically.”")

# ---------------------------------------------------------------- Where promises break
with t_break:
    conc = concentration(df)
    rep = repeat_by_experience(df)
    sk = slow_kept_vs_fast_broken(df)
    a, b = st.columns(2, gap="large")
    with a:
        st.subheader("Broken promises bunch up in a few conditions")
        long = conc[["Share of orders", "Share of broken promises"]].reset_index(names="Situation").melt(
            id_vars="Situation", var_name="Measure", value_name="Share")
        fig = px.bar(long, x="Situation", y="Share", color="Measure", barmode="group", height=360,
                     text=long["Share"].map("{:.0%}".format), color_discrete_map={"Share of orders": GREY,
                                                                                    "Share of broken promises": RED})
        fig.update_layout(yaxis=dict(tickformat=".0%", title=""), xaxis_title="", margin=dict(t=10, b=10, l=10, r=10),
                          legend=dict(orientation="h", y=-0.18, title=""))
        st.plotly_chart(fig, use_container_width=True)
    with b:
        st.subheader("A broken promise costs more than a slow one")
        fig = px.bar(rep, x="Experience", y="Rate", height=360, text=rep["Rate"].map("{:.0%}".format),
                     color="Experience", hover_data={"Orders": ":,", "Minutes": True},
                     color_discrete_sequence=[GREEN, GREEN, AMBER, RED, RED])
        fig.update_layout(yaxis=dict(tickformat=".0%", title="Ordered again within 14 days", range=[0, 0.85]), xaxis_title="",
                          margin=dict(t=10, b=10, l=10, r=10), showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    st.info(f"**Key insight:** orders that took **{sk['slow_kept_minutes']:.1f} min** but arrived within their promise were "
            f"followed by a repeat order **{sk['slow_kept_rate']:.0%}** of the time. Orders that took only "
            f"**{sk['fast_broken_minutes']:.0f} min** but broke a 10-minute promise: **{sk['fast_broken_rate']:.0%}**. "
            "Customers judge us against what we said, not against the clock.")
    c, e = st.columns(2, gap="large")
    with c:
        st.subheader("Broken promises by time of day")
        hb = (df[df["placed"]].groupby(["hour_band", "rain"])["on_time"].mean().rsub(1).rename("Broken").reset_index())
        hb["Weather"] = hb["rain"].map({True: "Rain", False: "Dry"})
        hb["hour_band"] = pd.Categorical(hb["hour_band"], HOUR_BANDS, ordered=True)
        hb = hb.sort_values("hour_band")
        fig = px.bar(hb, x="hour_band", y="Broken", color="Weather", barmode="group", height=330,
                     text=hb["Broken"].map("{:.0%}".format), color_discrete_map={"Dry": GREY, "Rain": RED})
        fig.update_layout(yaxis=dict(tickformat=".0%", title="Promises broken"), xaxis_title="",
                          margin=dict(t=10, b=10, l=10, r=10), legend=dict(orientation="h", y=-0.2, title=""))
        st.plotly_chart(fig, use_container_width=True)
    with e:
        st.subheader("Does the promise engine keep its word?")
        cal = calibration(model, test)
        fig = go.Figure()
        fig.add_bar(x=cal["Confidence"], y=cal["Arrived within promise"], name="Arrived within promise", marker_color=GREEN,
                    text=cal["Arrived within promise"].map("{:.0%}".format), textposition="outside")
        fig.add_scatter(x=cal["Confidence"], y=cal["Target"], name="Target", mode="markers+lines",
                        line=dict(color=INK, dash="dot"))
        fig.update_layout(height=330, yaxis=dict(tickformat=".0%", range=[0, 1.08], title="Orders on time (test month)"),
                          xaxis=dict(type="category", title="Promise confidence setting"), margin=dict(t=10, b=10, l=10, r=10),
                          legend=dict(orientation="h", y=-0.2))
        st.plotly_chart(fig, use_container_width=True)
        st.caption("Checked on orders the model never saw. It lands a little above target because promises are rounded up to "
                   "whole minutes and never go below 8 minutes.")

# ---------------------------------------------------------------- What-if
with t_whatif:
    st.write("Each lever rests on a planning assumption. Move them to see what changes per **100 checkout sessions**. "
             "The experiment replaces these guesses with measured numbers.")
    s1, s2, s3 = st.columns(3, gap="large")
    with s1:
        st.markdown("**A · A promise we can keep**")
        conf = st.slider("Promise confidence", 50, 98, 80, 2, format="%d%%",
                         help="Promise the minute that this share of similar past orders beat. Higher = safer but longer.") / 100
    with s2:
        st.markdown("**B · Proactive delay alert**")
        alert = st.toggle("Send an alert with a new time", True)
        cov = st.slider("Late orders spotted early enough to warn", 0, 100, 80, 5, format="%d%%", disabled=not alert) / 100
    with s3:
        st.markdown("**C · Automatic late credit**")
        credit = st.toggle("Credit when more than 5 minutes late", True)
        amt = st.slider("Credit amount (₹)", 10, 100, 25, 5, disabled=not credit)
    lv = Levers(conf, alert, cov, credit, amt)
    proj = projected(test, model, lv)
    m = st.columns(5)
    m[0].metric("Orders placed", f"{proj['placed']:.1f}", f"{proj['placed'] - base['placed']:+.1f} vs today")
    m[1].metric("Kept promises", f"{proj['kept']:.1f}", f"{proj['kept'] - base['kept']:+.1f} vs today")
    m[2].metric("On-time rate", f"{proj['on_time_rate']:.0%}", f"{(proj['on_time_rate'] - base['on_time_rate']) * 100:+.0f} pts")
    m[3].metric("Returning customers", f"{proj['returning']:.1f}", f"{proj['returning'] - base['returning']:+.1f} vs today")
    per_order = proj["credit_cost"] / proj["placed"]
    m[4].metric("Credit cost per order", f"₹{per_order:.2f}", help="Credits paid, spread over every order placed.")
    rel = proj["returning"] / base["returning"] - 1
    st.success(f"North star: **{base['returning']:.1f} → {proj['returning']:.1f}** returning customers per 100 checkout sessions "
               f"(**{rel:+.1%}** relative). Average promise shown: {base['avg_promise']:.1f} → {proj['avg_promise']:.1f} min.")
    c, e = st.columns([3, 2], gap="large")
    with c:
        st.markdown("**The sweet spot: how safe should the promise be?**")
        curve = confidence_curve(test, model, lv)
        long = curve.melt(id_vars="Confidence", value_vars=["Returning customers", "Kept promises", "Orders placed"],
                          var_name="Metric", value_name="Per 100 checkout sessions")
        fig = px.line(long, x="Confidence", y="Per 100 checkout sessions", color="Metric", facet_row="Metric", height=420,
                      facet_row_spacing=0.07, color_discrete_map={"Orders placed": GREY, "Kept promises": AMBER,
                                                                  "Returning customers": GREEN})
        fig.update_yaxes(matches=None, title="", tickformat=".0f")
        fig.for_each_annotation(lambda a: a.update(text=a.text.split("=")[-1], textangle=0, x=0.01, xanchor="left", y=a.y + 0.02,
                                                   yanchor="bottom", font=dict(size=13)))
        fig.add_vline(x=conf, line_dash="dot", line_color=INK)
        fig.update_traces(line=dict(width=3))
        fig.update_layout(xaxis=dict(tickformat=".0%", title="Promise confidence (dotted line = your setting)"),
                          margin=dict(t=25, b=10, l=10, r=10), showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    with e:
        st.markdown("**What each lever adds**")
        steps = lever_steps(test, model, lv)
        steps_long = steps.melt(id_vars="Lever", var_name="Outcome", value_name="Change per 100 checkout sessions")
        fig = px.bar(steps_long, x="Change per 100 checkout sessions", y="Lever", color="Outcome", barmode="group",
                     orientation="h", height=420, text=steps_long["Change per 100 checkout sessions"].map("{:+.1f}".format),
                     color_discrete_map={"Orders placed": GREY, "Kept promises": AMBER, "Returning customers": GREEN})
        fig.update_layout(yaxis=dict(title="", autorange="reversed"), margin=dict(t=10, b=10, l=10, r=10),
                          legend=dict(orientation="h", y=-0.22, title=""))
        fig.add_vline(x=0, line_color="#999")
        st.plotly_chart(fig, use_container_width=True)
    st.caption("Lever A **loses a few orders on purpose**: some promises get longer at peak hours and in the rain. It still grows "
               "returning customers, because a kept promise is worth more than a fast one that breaks. Kept promises alone peak "
               "near 92% confidence, which is why on-time rate is not the north star.")

# ---------------------------------------------------------------- Experiment
with t_exp:
    st.write("How many customers does the test need? Two-sided test, 5% significance, 80% power. Each customer is counted "
             "once, at their first checkout in the test.")
    e1, e2 = st.columns([2, 3], gap="large")
    with e1:
        metric = st.radio("Metric", ["Returning customers (primary)", "Kept promises (early read)", "Orders placed (guardrail)",
                                     "Support contacts per order (guardrail)"])
        defaults = {"Returning": (base["returning"], 4.0), "Kept": (base["kept"], 10.0), "Orders": (base["placed"], -2.0),
                    "Support": (base["support_per_100_orders"], -20.0)}
        default = defaults[metric.split()[0]]
        b0 = st.number_input("Baseline rate (%)", 0.5, 95.0, round(float(default[0]), 1), 0.1)
        ch = st.number_input("Change to detect (relative %)", -60.0, 60.0, default[1], 0.5,
                             help="Negative for a drop. The what-if tab suggests about +5% on the north star; we size for less.")
        traffic = st.number_input("New customers entering the test per week", 1_000, 500_000, 8_000, 500,
                                  help="Assumption: one test city, customers reaching checkout for the first time during the test.")
    with e2:
        try:
            n = sample_size_per_arm(b0 / 100, ch / 100)
            wk = weeks_to_run(n, int(traffic))
            r1, r2 = st.columns(2)
            r1.metric("Customers per arm", f"{n:,}")
            r2.metric("Weeks of traffic", wk)
            note = "We always run at least 2 full weeks so every weekday, weekend and weather pattern is covered."
            if metric.startswith("Returning"):
                note += f" Then 14 days of follow-up, so a full read takes about {max(wk, 2) + 2} weeks."
            st.caption(note)
            rows = []
            sign = 1 if ch >= 0 else -1
            for c in (2, 3, 4, 5, 6):
                nn = sample_size_per_arm(b0 / 100, sign * c / 100)
                rows.append({"Change to detect": f"{sign * c:+d}%", "Customers per arm": f"{nn:,}",
                             "Weeks of traffic": weeks_to_run(nn, int(traffic))})
            st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)
        except ValueError as err:
            st.error(f"Can't size this: {err}")

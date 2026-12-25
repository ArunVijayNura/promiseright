# 7 · Prototype

← [Experiment](06-experiment.md) · Next: [Launch & review →](08-launch-and-review.md)

**[▶ Open the live prototype](https://promiseright.streamlit.app/)**

The prototype makes the promise engine concrete: build an order, see what the app promises today and what PromiseRight would promise, and see exactly why.

## Four tabs

| Tab | What it shows | Who it's for |
|---|---|---|
| 🎯 **Promise engine** | Pick a situation or set the conditions; compare today's promise with PromiseRight's, the chance each is kept, the minutes each condition adds, and the delay alert | Design, ops, engineering |
| 📉 **Where promises break** | Which conditions break promises, the trust cliff, broken promises by hour and weather, and a calibration check on unseen orders | Leadership, data science |
| 🎚️ **What-if impact** | Move each lever's assumption; see orders, kept promises, returning customers and credit cost per 100 checkout sessions, plus the "sweet spot" curve | PM, finance |
| 🧪 **Experiment planner** | Customers and weeks for the primary metric, the early read and the guardrails | PM, data science |

<p align="center"><img src="img/engine.jpg" alt="Promise engine: today's promise vs PromiseRight" width="90%"></p>

## One order, two promises

*Dinner rush in the rain, 2.2 km, 8 items, 11 orders waiting at the store, 1 free rider:*

| | Today | PromiseRight |
|---|:-:|:-:|
| Promise shown | 10 min | **13–17 min** |
| Chance it's kept | 6% | **84%** |

The "why" chart breaks the likely 13 minutes down from a plain 8-minute order: store backlog +2.4, rain +1.4, few riders +0.8, the rest small.

## How the promise engine works

| Step | Rule |
|---|---|
| Predict | Log-linear model on distance, basket, backlog, free riders, rain and time of day, trained on "last month" |
| Promise | The minute that 80% of similar past orders beat, rounded up |
| Limits | Never under 8 minutes; 45+ becomes "store is very busy" |
| Range | Shown when the likely and safe times are 4+ minutes apart (about 9% of checkouts) |
| Alert | Live estimate 3+ minutes past the promise → one alert with a reason and a new time |
| Credit | Late by 5+ minutes vs the original promise → ₹25, automatically |

**Is it calibrated?** On orders the model never saw, the 80% setting lands **84%** on time and the 90% setting **92%**. It sits a little above target because promises are rounded up and floored at 8 minutes.

**It's not just "longer".** Compared with today's rule, 28% of promises get *shorter*, 20% stay the same and 52% get longer. Calm-hour promises average 10.7 minutes (today 11.3); peak and rain average 13.5.

## Impact with the planning assumptions

Per 100 checkout sessions, with the default assumptions:

| Lever | Orders placed | Kept promises | Returning customers |
|---|:-:|:-:|:-:|
| A · A promise we can keep | **−1.4** | +9.6 | +1.59 |
| B · Proactive delay alert | 0.0 | 0.0 | +0.84 |
| C · Automatic late credit | 0.0 | 0.0 | +0.15 |
| **Total** | **72.5 → 71.1** | **50.3 → 59.9** | **47.0 → 49.6 (+5.5%)** |

Also: on-time rate 69% → 84%, support contacts 3.2 → 2.4 per 100 orders, credit cost about ₹0.91 per order.

**The sweet spot.** Returning customers are almost flat between 72% and 80% confidence (peak at 76%) and fall fast past 90%. Kept promises keep rising until 92%. We pick **80%**: it keeps two more promises per 100 sessions than 76% for a cost of 0.04 returning customers.

**The cheap lever is strong.** The alert alone, on today's promise, adds about +1.7 returning customers. It can't prevent a single broken promise, though, which is why A is still the core. Every uplift is an assumption until the [experiment](06-experiment.md) replaces it; that's why they're sliders.

## How it's built

- [`data.py`](../src/promiseright/data.py): 30,000 synthetic checkout sessions with conditions, actual delivery time, orders, cancels, support contacts and repeat orders
- [`eta.py`](../src/promiseright/eta.py): the promise engine: fit, quantile promise, range text, explanation, calibration
- [`impact.py`](../src/promiseright/impact.py): discovery views and the what-if model with every assumption named
- [`experiment.py`](../src/promiseright/experiment.py): two-proportion sample-size calculator
- 15 tests in CI, including "a broken promise hurts more than a slow kept one", "the promise is calibrated on unseen orders" and "padding everything is not the answer"

# 6 · Experiment

← [Metrics](05-metrics.md) · Next: [Prototype →](07-prototype.md)

## Hypothesis

> If customers see a **promise the app can keep** (short where it's safe, longer where it isn't), and get **an alert with a new time before a delay**, then **more of them will order again**, because fewer promises break and the ones that do hurt less, even though slightly fewer people order at peak.

## Design

- **Unit:** customer, assigned at their first checkout during the test; each customer counted once
- **Split:** 50/50, PromiseRight vs today's fixed 10 / 15 rule
- **Where:** one test city, all stores
- **Traffic assumption:** **8,000 customers a week** reach checkout for the first time during the test (illustrative)

**Why split by customer, not by store or hour?** PromiseRight changes what we *show*, not how stores pick or riders deliver, so both arms share the same operation without spilling into each other. If a later version changes dispatch (for example, holding riders for long promises), switch to a switchback design by store and hour.

## Sample size

| Metric | Baseline | Change to detect | Per arm | Weeks of traffic |
|---|:-:|:-:|:-:|:-:|
| **Returning customers (primary)** | 47.0% | +4% relative | 11,084 | 3 (+2 weeks follow-up) |
| Returning customers | 47.0% | +3% relative | 19,697 | 5 (+2 weeks follow-up) |
| Kept promises (early read) | 50.3% | +10% relative | 1,546 | 1 |
| **Orders placed (guardrail)** | 72.5% | −2% relative | 15,125 | **4** |
| Support contacts (guardrail) | 3.2% | −20% relative | 10,719 | 3 |

α = 0.05 two-sided, power = 0.80. Calculator: [experiment.py](../src/promiseright/experiment.py), also in the [prototype](https://promiseright.streamlit.app/).

**Decisions:**
- The model projects **+5.5%** on the north star; we size for **+4%**, because projections are usually optimistic.
- **The guardrail sets the test length, not the primary metric.** Seeing a 2% drop in orders placed needs 15,125 customers per arm, so we enrol for **4 weeks**, then wait 14 days for the repeat window: a full read about **6 weeks** after launch.
- Kept promises can be read after a few days. If PromiseRight isn't keeping more promises in week 1, something is broken: stop and check.

## Decision rules

| Result | Decision |
|---|---|
| Returning up ≥ 4%, orders placed down ≤ 2.5%, no other guardrail breached | Ship to 100% of the city, then roll out city by city |
| Returning up, but orders placed down more than 2.5% | Lower the confidence setting (80% → 76%) and re-test; the curve is flat there |
| Kept promises up, returning flat | Ship B (alert) on its own; dig into whether broken promises matter less than discovery says |
| Actual delivery time rises in the test arm | Pause: the "promise doesn't change speed" assumption has failed |

## Threats to validity

- **Weather:** both arms see the same weather, but a dry test month would understate the value (promises break most often in the rain). Record the share of rainy sessions and extend the test if it's unusual.
- **Novelty:** compare weeks 1–2 with weeks 3–4.
- **Ops reaction:** store teams may see longer promises and slow down (see counter-metrics).
- **Bundled levers:** v1 tests the package. Per-lever effects come from input metrics, plus a follow-up test of B alone (it's cheap and may ship first).

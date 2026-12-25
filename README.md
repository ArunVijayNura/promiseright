<div align="center">

# ⏱️ PromiseRight

### Delivery promises a quick-commerce app can keep: a product case study from problem to launch

[![Live prototype](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://promiseright.streamlit.app/)
[![CI](https://github.com/ArunVijayNura/promiseright/actions/workflows/ci.yml/badge.svg)](https://github.com/ArunVijayNura/promiseright/actions/workflows/ci.yml)
![Type](https://img.shields.io/badge/type-PM%20case%20study-0C8A5B)
![Domain](https://img.shields.io/badge/domain-quick%20commerce%20%C2%B7%20trust-1f6feb)
![License](https://img.shields.io/badge/license-MIT-green)

**[▶ Try the prototype](https://promiseright.streamlit.app/)** · **[Read the PRD](docs/04-prd.md)** · **[See the metrics](docs/05-metrics.md)**

</div>

---

## The problem in 30 seconds

Quick-commerce apps promise groceries in "10 minutes", and the promise at checkout is often why people order. But it's usually a fixed rule (here: 10 minutes up to 2.5 km, 15 beyond), so rain, the dinner rush and a backed-up store change nothing.

Discovery found that **31% of orders break the promise**, and it isn't random: **71% in peak hours with rain, 15% on a calm afternoon**. Meanwhile far-away customers at quiet hours are told 15 minutes when 11 would do.

**PromiseRight** shows a promise the app can keep for *each* order (short where it's safe, longer or a range where it isn't), sends **one alert with a new time** before a delay, and credits ₹25 automatically when an order is very late.

**Goal:** grow **returning customers** by **4%**, while losing no more than 2.5% of orders.

## The key insight

> **Customers judge us against what we said, not against the clock.**
> Orders that took **14.5 minutes** but kept their promise were followed by a repeat order **72%** of the time. Orders that took only **12 minutes** but broke a 10-minute promise: **50%**.

<p align="center"><img src="docs/img/engine.jpg" alt="PromiseRight promise engine" width="92%"></p>

## The case study, step by step

Each step is a short page, about a 2-minute read.

| | Step | What's inside | PM skill |
|:-:|---|---|---|
| 1 | **[Problem](docs/01-problem.md)** | Who's affected, how big it is, the goal, what's out of scope | Problem framing · sizing |
| 2 | **[Discovery](docs/02-discovery.md)** | Personas, the delivery journey, five findings, the trust cliff | User empathy · research synthesis |
| 3 | **[Prioritisation](docs/03-prioritisation.md)** | Ten ideas scored with RICE, and the two top scorers rejected on purpose | Prioritisation · trade-offs |
| 4 | **[PRD](docs/04-prd.md)** | Goals and non-goals, user stories, requirements, edge cases, fairness, risks | Spec writing |
| 5 | **[Metrics](docs/05-metrics.md)** | North star, metric tree, guardrails, counter-metrics | Metric design |
| 6 | **[Experiment](docs/06-experiment.md)** | Hypothesis, why split by customer, sample sizes, decision rules | Experimentation |
| 7 | **[Prototype](docs/07-prototype.md)** | Live promise engine, where promises break, what-if model, experiment planner | Shipping · working with engineering & data science |
| 8 | **[Launch & review](docs/08-launch-and-review.md)** | Shadow mode, checklist, stakeholders, mock post-launch review, roadmap | Go-to-market · iteration |

## Five decisions worth discussing

1. **North star is returning customers, not on-time rate.** Adding 5 minutes to every promise gets on-time to 94% and *loses* customers. → [Metrics](docs/05-metrics.md#north-star-returning-customers)
2. **Reject the idea with the highest RICE score.** "Pad every promise" scores 240 and backfires: −6.3 orders per 100 sessions and fewer returning customers. → [Prioritisation](docs/03-prioritisation.md#where-we-overrode-the-score)
3. **Promise at 80% confidence, not where kept promises peak (92%).** Returning customers are flat from 72% to 80% and fall fast after 90%. → [Prototype](docs/07-prototype.md#impact-with-the-planning-assumptions)
4. **Accept fewer orders on purpose.** Longer promises at peak cost 1.4 orders per 100 sessions but keep 9.6 more promises and grow returning customers 5.5%. And 28% of promises get *shorter*. → [Prototype](docs/07-prototype.md#how-the-promise-engine-works)
5. **Let the guardrail set the test length.** The primary metric needs 3 weeks; detecting a 2% drop in orders needs 4, so the test runs 4. → [Experiment](docs/06-experiment.md#sample-size)

## The prototype

| Promise engine: today vs PromiseRight, and why | Where promises break |
|---|---|
| <img src="docs/img/engine.jpg" alt="Promise engine"> | <img src="docs/img/breaks.jpg" alt="Where promises break"> |

| What-if impact and the sweet spot | Experiment planner |
|---|---|
| <img src="docs/img/whatif.jpg" alt="What-if impact"> | <img src="docs/img/experiment.jpg" alt="Experiment planner"> |

**Under the hood:** 30,000 synthetic checkout sessions with store, rider, weather and basket conditions; an explainable delivery-time model whose 80% promise is checked on unseen orders; a what-if model with every assumption named; and a sample-size calculator, all tested in CI.

```bash
git clone https://github.com/ArunVijayNura/promiseright.git && cd promiseright
pip install -e ".[dev]"
pytest -q                     # 15 tests
streamlit run app/app.py      # open http://localhost:8501
```

## A note on honesty

Real delivery data isn't public. All numbers come from a [synthetic generator](src/promiseright/data.py) whose assumptions are written at the top of the file. Personas are **illustrative composites**, impact figures rest on **named planning assumptions**, and the post-launch review is a **mock** that shows the format, not real results. This is an independent case study about quick-commerce apps in general; it isn't affiliated with any company.

## Repo map

```
docs/               the 8-step case study (start here)
app/app.py          live prototype (Streamlit)
src/promiseright/   data · promise engine · impact model · experiment sizing
tests/              unit tests, run in CI
```

---

<sub>Built by [Arun Vijay](https://github.com/ArunVijayNura) · MIT licence</sub>

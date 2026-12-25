# 8 · Launch & review

← [Prototype](07-prototype.md) · [Home](../README.md)

## Rollout

| Stage | Who | Length | Move on when |
|---|---|---|---|
| Shadow mode | All orders in the test city; promise computed but not shown | 2 weeks | Calibration within 3 points of target in every store |
| Experiment | New-to-test customers in one city, 50/50 | 4 weeks enrolment + 14-day follow-up | [Decision rules](06-experiment.md#decision-rules) |
| Ramp | Rest of the city, then city by city | 4–6 weeks | Guardrails hold; each new city does 1 week of shadow mode first |

**Kill switches:** the range text, the alert and the credit can each be turned off without an app release. The confidence setting can be changed per city. If the model fails, the app falls back to today's 10 / 15 rule.

## Launch checklist

- [ ] Shadow-mode calibration report per store, signed off by data science
- [ ] Marketing and legal agree the "10-minute" wording for ads and the app
- [ ] Alert copy reviewed: plain reason, new time, never blames the rider
- [ ] Support briefed: ranges, alerts and automatic credits; macro for "why is it 17 minutes?"
- [ ] Finance approves the credit budget and the ₹1.50-per-order guardrail
- [ ] Dashboards: returning customers, kept promises, orders placed, actual delivery time, support, credit cost
- [ ] Fallback rule tested by switching the model off in staging

## Stakeholders

| Who | What they care about | How we keep them in |
|---|---|---|
| Marketing / brand | The "10-minute" promise | Show that calm-hour promises get shorter; agree wording early |
| Dark-store and rider ops | Not being blamed; not being rushed | Promise reflects their real backlog; weekly per-store on-time report |
| Growth | Orders placed | Agree up front that a ≤2.5% dip is the price of trust |
| Finance | Credit cost | Credits only for 5+ min late; cost guardrail and kill switch |
| Support | "Where is my order?" chats | Alerts go out before the countdown hits zero |
| Leadership | Customers who come back | One weekly chart: orders placed, kept promises, returning customers |

## Post-launch review (illustrative mock)

> *This review is a **mock**. It shows the format, not real results.*

| | Goal | Result | |
|---|:-:|:-:|:-:|
| Returning customers | +4% | +4.6% | ✅ |
| Orders placed | ≥ −2.5% | −1.8% | ✅ |
| On-time rate | ≥ 84% | 83% | ⚠️ close |
| Support contacts per 100 orders | No increase | −21% | ✅ |
| Median actual delivery time | No increase | +0.1 min | ✅ within noise |
| Credit cost per order | ≤ ₹1.50 | ₹1.10 | ✅ |

**What we learned (mock):**
1. The alert did more than planned on support: chats dropped most in the first 5 minutes after the original promise.
2. On-time was below target in two new stores where the model had little history. New stores need a wider promise until they have 4 weeks of data.
3. Ranges ("13–17 min") converted as well as single numbers at the same upper end. Worth testing ranges more widely.

## Roadmap

| Now | Next | Later |
|---|---|---|
| Roll out city by city with shadow mode first | Wider promise for new stores until they have history | Use broken-promise hot spots to plan rider shifts with ops |
| Weekly calibration report | Test the alert alone in cities not yet on the model | Offer a scheduled slot when the promise is 25+ minutes |
| | Test ranges for more orders | Stronger model (live traffic, picker speed) behind the same product |

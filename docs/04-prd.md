# 4 · PRD: PromiseRight v1

← [Prioritisation](03-prioritisation.md) · Next: [Metrics →](05-metrics.md)

| | |
|---|---|
| **Status** | Ready for review (case study) |
| **Team** | PM, 2 backend engineers, Android + iOS engineers, designer, content designer, data scientist; ops, support, marketing and finance partners |
| **Target** | Experiment in 6 weeks |

## Goals

1. Grow returning customers from **47.0 to ≥ 48.9 per 100 checkout sessions**
2. Keep at least 84% of promises (today: 69%)
3. Lose no more than 2.5% of orders placed while doing it

## Non-goals

- Making delivery faster. **We change the promise, not the operation.**
- Maximising on-time rate for its own sake. We accept some broken promises rather than padding every order (see [metrics](05-metrics.md)).
- Changing the "10-minute" brand. Most calm-hour orders still show 10 minutes or less.

## User stories

- **As Ananya**, ordering at dinner peak in the rain, I want a time I can plan around, **so that** dinner isn't late because I trusted the app.
- **As Rohit**, 3.5 km away at a quiet hour, I want the real (shorter) time, **so that** I don't walk to the shop instead.
- **As anyone**, if my order is going to be late, I want to know as soon as the app knows, with a new time, **so that** I'm not staring at a countdown that hit zero.
- **As a support agent**, I want very late orders to be made right automatically, **so that** I'm not handing out credits one chat at a time.

## Requirements

| ID | Requirement | Priority |
|---|---|:-:|
| **A · A promise we can keep** | | |
| A1 | At checkout, predict the delivery time from distance, basket size, store backlog, free riders, rain and time of day ([eta.py](../src/promiseright/eta.py)) | P0 |
| A2 | Promise the minute that **80%** of similar past orders beat (configurable per city without an app release) | P0 |
| A3 | Never promise under 8 minutes; above 45, show "store is very busy" instead of a number | P0 |
| A4 | Show a range ("13–17 min") when the likely and safe times are 4+ minutes apart | P1 |
| A5 | Re-check calibration weekly per city; alert the team if on-time drifts 3+ points from target | P0 |
| **B · Proactive delay alert** | | |
| B1 | When the live estimate passes the promise by 3+ minutes, send **one** alert with a reason and a new time | P0 |
| B2 | Alert before the promise passes, never after; at most two alerts per order | P0 |
| B3 | Plain reasons only ("heavy demand near you", "rain"); never blame the rider | P0 |
| **C · Automatic late credit** | | |
| C1 | Late by more than 5 minutes against the *original* promise → ₹25 to the wallet, automatically | P1 |
| C2 | Credit is per order, not stackable with support credits for the same order | P1 |

## Edge cases

- **Customer changes the address or adds items after ordering:** recompute the promise and tell them the new time.
- **Order cancelled by the store (item out of stock):** no promise was broken by the customer; full refund rules apply, no late credit.
- **Model or data outage:** fall back to today's fixed 10 / 15 rule, flagged on the dashboard.
- **Very long promise at checkout (25+ min):** suggest a scheduled slot instead.

## Privacy and fairness

- The model uses order and store conditions only: no customer identity, history, device or spending. Two customers ordering the same basket from the same place at the same time see the same promise.
- Check the promise isn't systematically longer for particular areas because of how the data was collected; report on-time rate by area monthly.

## Risks

| Risk | Mitigation |
|---|---|
| Fewer orders because some promises get longer | Guardrail at −2.5%; most calm-hour promises get *shorter*; size the test for the guardrail |
| Marketing's "10-minute" message clashes with 15-minute promises | Agree the wording before launch: "10 minutes when we can, and we'll always tell you the truth" |
| Ops slows down because promises are longer | Counter-metric on actual delivery time ([metrics](05-metrics.md#counter-metric-thinking)) |
| The model drifts (new store, monsoon) | Weekly calibration check (A5) and fallback rule |

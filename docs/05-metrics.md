# 5 · Metrics

← [PRD](04-prd.md) · Next: [Experiment →](06-experiment.md)

## North star: returning customers

> **Per 100 checkout sessions, how many placed the order, didn't cancel, and ordered again within 14 days.**

Today: **47.0**.

**Why not on-time rate?** It's the obvious metric and it's easy to game: just promise longer. Adding 5 minutes to every promise lifts on-time to 94% in the model, but loses 6.3 orders per 100 sessions and *lowers* returning customers to 46.5. Even "kept promises per 100 sessions" keeps rising until a 92% confidence setting, long past the point where we start buying punctuality with lost orders.

**Why not orders placed?** It rewards over-promising: a "10 minutes" we can't keep wins the checkout and loses the customer.

Returning customers only rise if the promise is short enough to win the order **and** honest enough to keep the customer. That's the whole trade-off in one number.

## Metric tree

```mermaid
graph TD
    NS["⭐ Returning customers<br/>47.0 per 100 sessions"] --> P["Orders placed<br/>72.5"]
    NS --> R["Came back after ordering"]
    P --> P1["Average promise shown<br/>11.3 min"]
    R --> R1["Kept promises<br/>50.3 per 100 sessions"]
    R --> R2["Late by 5+ min<br/>6.4% of orders"]
    R2 --> R3["Warned before the promise passed<br/>— (new)"]
```

## Input metrics

| Lever | Metric | Today |
|---|---|:-:|
| A | On-time rate (orders within the promise) | 69% |
| A | Average promise shown | 11.3 min |
| A | Calibration gap (on-time minus 80% target) | — (new) |
| B | Late orders warned before the promise passed | — (new) |
| C | Orders late by 5+ min | 6.4% |

## Guardrails

| Guardrail | Why it could get worse | Limit |
|---|---|---|
| Orders placed per 100 sessions | Longer promises at peak | No more than 2.5% lower |
| Average promise shown | Promise creep | ≤ 13 min |
| Support contacts per 100 orders | Confusing ranges or alerts | No increase (today 3.2) |
| Credit cost per order | Lever C over-fires | ≤ ₹1.50 |
| Order cancellations | Alerts make people cancel | No increase |

## Counter-metric thinking

- **Actual delivery time must not rise.** The whole model assumes the promise doesn't change how fast orders arrive. If pickers or riders relax because the app now says 15 minutes, we'd see on-time go up for the wrong reason. Track median actual minutes by store and hour.
- **Orders placed will dip a little** (the model says 72.5 → 71.1). That's deliberate: those were orders won by a promise we'd break. Report it next to returning customers so nobody reads it alone.

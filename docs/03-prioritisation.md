# 3 · Prioritisation

← [Discovery](02-discovery.md) · Next: [PRD →](04-prd.md)

## Ideas considered

Ten ideas came out of discovery, scored with **RICE** (Reach × Impact × Confidence ÷ Effort).

- **Reach:** share of checkout sessions or orders affected
- **Impact:** effect on returning customers (3 = big, 2 = medium, 1 = small, 0.5 = minimal)
- **Confidence:** how strong the evidence is
- **Effort:** engineering + design person-months

| # | Idea | Reach | Impact | Confidence | Effort | **RICE** |
|---|---|:-:|:-:|:-:|:-:|:-:|
| 1 | Add 5 minutes to every promise | 100% | 1 | 60% | 0.25 | **240** |
| 2 | Drop the number: show "arriving soon" | 100% | 1 | 30% | 0.25 | **120** |
| 3 | **Proactive delay alert with a new time** | 31% | 2 | 80% | 1 | **49.6** |
| 4 | **Per-order promise from a delivery-time model** | 100% | 2 | 70% | 3 | **46.7** |
| 5 | Hire more riders for peak hours | 55% | 2 | 80% | 6 | **14.7** |
| 6 | Better live rider-tracking map | 100% | 0.5 | 50% | 2 | **12.5** |
| 7 | No two-order rider batching at peak | 49% | 1 | 50% | 2 | **12.3** |
| 8 | **Show a range when the order is uncertain** | 9% | 1 | 50% | 0.5 | **9.0** |
| 9 | **Automatic credit when more than 5 minutes late** | 6.5% | 1 | 60% | 0.5 | **7.8** |
| 10 | Store "busy mode" at extreme backlog | 7% | 1 | 50% | 1 | **3.5** |

## Decision

**v1 is PromiseRight: three levers.**

| Lever | Idea | Why |
|---|---|---|
| **A · A promise we can keep** | #4, with #8 (range) built in | The only lever that *prevents* broken promises. Shortens promises where they're safe, too. |
| **B · Proactive delay alert** | #3 | Cheap, and softens the broken promises A can't prevent |
| **C · Automatic late credit** | #9 | Small, for the worst cases only (late by 5+ min). Behind a flag; kept only if it pays back. |

## Where we overrode the score

- **#1 (add 5 minutes everywhere) scores 240 but is out.** It's the "obvious" fix and it backfires. In the model, on-time rises to 94%, but orders placed fall from 72.5 to 66.1 per 100 sessions and **returning customers fall** (47.0 → 46.5). It pads the 70% of orders that were going to be on time anyway.
- **#2 ("arriving soon") scores 120 but is out.** It gives up the product's core promise. Confidence is low for a reason: we'd be guessing what customers do without a number.
- **#5 (more riders) is a real fix but an ops investment**, not a product change. PromiseRight makes it better targeted: the promise engine shows exactly which stores and hours break (see [roadmap](08-launch-and-review.md#roadmap)).
- **#9 scores low but ships as P1** because it's cheap, only touches the worst 6.5% of orders, and support asked for it. It has a cost guardrail and a kill switch.

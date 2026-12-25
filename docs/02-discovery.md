# 2 · Discovery

← [Problem](01-problem.md) · Next: [Prioritisation →](03-prioritisation.md)

## Who we talked to (illustrative composites)

> *These personas are **illustrative composites** built for the case study, not real people.*

| Persona | Situation | In their words |
|---|---|---|
| **Ananya**, working parent | Orders dinner ingredients at 7:30 PM, often in the monsoon | "If it says 10 minutes, I start cooking. When it takes 20, dinner is late and I feel stupid for trusting it." |
| **Rohit**, student | Late-night snacks, lives 3.5 km from the store | "It always says 15 minutes, so half the time I just walk to the shop instead." |
| **Meera**, monthly top-up | Big basket of 18 items on Sunday morning | "I don't mind 20 minutes. I mind being told 10 and then waiting." |
| **Store manager** | Runs a dark store at dinner peak | "When it rains I can see the backlog building. The app keeps promising 10 anyway." |
| **Support agent** | Handles "where is my order?" chats | "Most angry chats start the minute the timer hits zero, not when the order is actually slow." |

## The delivery journey

```mermaid
graph LR
    A["Checkout<br/>promise shown"] --> B["Order placed"]
    B --> C["Picking at the store<br/>items + backlog"]
    C --> D["Waiting for a rider<br/>free riders nearby"]
    D --> E["Travel<br/>distance, rain"]
    E --> F{"Within the<br/>promise?"}
    F -->|yes| G["Trust ✔<br/>73% order again"]
    F -->|no| H["Trust ✘<br/>36–50% order again"]
```

## Five findings

1. **Today's rule breaks almost a third of promises.** 30% of placed orders arrive after the time shown.
2. **Broken promises bunch up in a few conditions.** Peak hours are 49% of orders but 57% of broken promises. Rain (with or without a peak) is 12% of orders but 24% of broken promises. Peak + rain breaks **71%** of the time; a calm hour breaks 15%.
3. **The fixed rule is wrong in both directions.** Far orders get 15 minutes and break *less* often (28%) than near ones (31%), so we're over-promising slowness to exactly the customers most likely to give up on "quick" commerce.
4. **There's a trust cliff, and it's at the promise, not at a number of minutes.**

   | How it arrived vs the promise | Ordered again within 14 days |
   |---|:-:|
   | Early by 3+ min | 73% |
   | On time | 73% |
   | Late 1–5 min | **50%** |
   | Late 5–10 min | 39% |
   | Late 10+ min | 36% |

   Even a 1–5 minute miss costs 23 points. Speed matters a little; the broken promise matters a lot.
5. **Very late orders drive support.** Orders more than 5 minutes late are about 6.5% of orders but **41% of support contacts**, and most start the moment the countdown hits zero.

## So what

The fix isn't "deliver faster everywhere" (expensive, slow) or "promise longer everywhere" (loses orders). It's **promise accurately per order**: keep short promises where they're safe, lengthen them only where the data says they'll break, and tell people *before* the promise passes when something goes wrong.

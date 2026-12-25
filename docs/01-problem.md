# 1 · Problem

← [Home](../README.md) · Next: [Discovery →](02-discovery.md)

## The situation

Quick-commerce apps sell speed: groceries in "10 minutes". At checkout the app shows a delivery promise, and that number is often the reason the customer orders at all.

The common way to set it is a fixed rule. In this case study: **10 minutes up to 2.5 km, 15 minutes beyond**, in every condition. Rain, the dinner rush or a store with 11 orders waiting to be picked change nothing.

So the promise fails in two ways:

- **At peak hours and in the rain it's too short.** The order arrives late, the customer feels misled, and they're less likely to come back.
- **When the store is quiet and the customer is far away, it's too long.** Some people don't order at all, because 15 minutes doesn't feel "quick".

## How big is it (synthetic sample: 30,000 checkout sessions)

Per 100 checkout sessions (people who reached the checkout screen):

| Step | Per 100 sessions |
|---|:-:|
| Placed the order | 72.5 |
| Arrived within the promise | **50.3** |
| Arrived late (broke the promise) | 22.2 |
| Arrived more than 5 minutes late | 4.6 |
| **Ordered again within 14 days** | **47.0** |

Two numbers stand out:

- **31% of placed orders break the promise**, and it isn't random: in peak hours *and* rain it's **71%**, on a calm afternoon **15%**.
- **A broken promise costs more than a slow delivery.** Orders that took 14.5 minutes but arrived within their promise were followed by a repeat order **72%** of the time. Orders that took only 12 minutes but broke a 10-minute promise: **50%**.

## Goal

**PromiseRight:** show a delivery time the app can keep, warn people early when it slips, and make it right when it's very late, so more customers come back.

| Goal | Today | Target |
|---|:-:|:-:|
| Returning customers per 100 checkout sessions | 47.0 | **≥ 48.9** (+4% relative) |
| Orders placed per 100 checkout sessions | 72.5 | **no more than 2.5% lower** |

## Out of scope

- Making deliveries faster (more riders, more stores, better picking). That's the ops roadmap. This project changes what we *promise*, not how fast we deliver.
- Delivery fees and surge pricing
- Scheduled (later-today) delivery slots

## About the data

Real delivery data isn't public. All numbers come from the project's [synthetic generator](../src/promiseright/data.py), whose assumptions are written at the top of the file. Treat them as a realistic illustration of the problem's shape, not facts about any real app. This is an independent case study, not affiliated with any company.

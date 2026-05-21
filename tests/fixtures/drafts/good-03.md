<!-- regression: good - smb restaurant inventory SMS bot with concrete SMS-first workflow vs Toast inventory, quoted r/smallbusiness evidence -->

---
id: 2026-05-21-smb-restaurant-sms-inventory
title: SMS inventory-snapshot bot for restaurant managers
domain: smb
date: 2026-05-21
sources:
  - reddit: https://reddit.com/r/smallbusiness/comments/1smb321/toast_inventory_module_is_a_joke_for_actual_counts/
  - reddit: https://reddit.com/r/restaurateur/comments/1smb654/closing_count_sheets_taking_45_min_every_night/
status: proposed
tags: [restaurants, inventory, sms]
embedding_id: 2026-05-21-smb-restaurant-sms-inventory
---

## Problem statement
> "My closing manager spends 45 minutes typing inventory into a tablet every night. Toast's inventory module wants a full SKU setup we will never finish, so we just don't track shrink." - r/smallbusiness
Independent restaurant operators report this nightly: front-line staff won't touch tablet-based inventory workflows, so shrinkage and reorder timing are eyeballed. Intensity is high because food cost is the largest controllable margin lever.

## Target user + domain
- **Who:** Independent restaurant operators with 1-3 locations, no dedicated inventory clerk
- **Domain:** smb
- **Segment hint:** ~200k US independent full-service restaurants

## Proposed software concept
A texting bot that pings the closing manager with a short rotating subset of the top 20 cost items each night ("Reply with case count: chicken thighs, romaine, fryer oil"). Replies parse into a running inventory model that flags variance against expected usage from POS sales. No app install, no SKU configuration upfront — the bot learns the item list from the first two weeks of replies.

## Why-now + differentiation
- Twilio Messaging + cheap LLM parsing of free-text replies ("2 cases plus a half") finally makes it tractable to accept messy SMS input without a strict schema
- Toast and Square inventory modules require a full menu-mapped SKU table before they produce any output — operators abandon during setup; we deliver value from the first reply
- Differentiator: the workflow lives entirely in SMS where line staff already are; no new device, no new login, and variance alerts route to the owner without the manager having to surface them

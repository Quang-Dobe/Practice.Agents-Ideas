---
id: 2026-06-27-fintech-scam-vetting-second-opinion
title: Scam second-opinion that vets an offer or counterparty before money moves
domain: fintech
date: 2026-06-27
sources:
  - stackexchange: https://money.stackexchange.com/search?q=received+%241000+asked+to+send+back
  - stackexchange: https://money.stackexchange.com/search?q=distant+relative+inheritance+scam
  - stackexchange: https://money.stackexchange.com/search?q=friend+MLM+ponzi
status: proposed
tags: [fraud-detection, scam-prevention, consumer-protection, counterparty-vetting]
embedding_id: 2026-06-27-fintech-scam-vetting-second-opinion
---

## Problem statement
> "Received $1000 asked to send back (mule scam)" - money.SE

Consumers cannot reliably tell a financial scam from a real offer until the money is already gone. This cluster groups 3 recurring traps — the reversible-payment money-mule setup, the fake distant-relative inheritance, and the MLM/Ponzi pitch a friend has fallen for — and carries an aggregate pain score of 662, the second-highest in the fintech batch. Intensity is high because the losses are irreversible and often relational: people post not only about their own near-misses but about a friend or family member they cannot talk out of it. The shared gap is the lack of any trustworthy, self-serve way to vet a counterparty or pressure-tactic in the moment, before sending funds.

## Target user + domain
- **Who:** Everyday consumers 25-65 facing an unexpected money request — a too-good gig payment, a windfall notice, a "business opportunity" from someone they know — plus the worried friend/family member trying to intervene.
- **Domain:** fintech
- **Segment hint:** FTC consumer-fraud reports run into the millions of cases per year in the US; the recurring "is this a scam?" question volume on money.SE and r/personalfinance is a direct proxy for self-serve demand.

## Proposed software concept
A self-serve scam second-opinion tool. The user pastes the message, offer, or describes the situation (who is asking, for what, with what urgency, and whether the payment is reversible). It returns a plain-language risk read: the specific scam pattern it matches (mule reversal, advance-fee inheritance, recruitment-based MLM), the tell-tale signals it found, and the concrete next step — stop, verify a specific way, or report. A second mode produces a non-confrontational script and evidence summary the user can hand to a friend who is being recruited, so the worried-bystander case is a first-class output, not an afterthought.

## Why-now + differentiation
- **Tech enabler:** LLMs can now parse a raw message or freeform description and map it to known fraud playbooks in seconds — earlier rule-based filters needed structured input the victim never has.
- **Gap vs existing tools:** The FTC and BBB Scam Tracker are report-after-the-loss databases, and bank fraud alerts fire only on transactions already in flight — none give a pre-send, situation-specific verdict on an arbitrary offer.
- **Differentiator:** We vet the offer before money moves and explicitly support the intervene-for-a-friend case with a ready-to-use script, turning "is this a scam?" into an actionable answer instead of a forum thread.

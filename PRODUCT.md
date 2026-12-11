# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users
- **Small and marginal farmers in Karnataka** (demo farmer: 2 acres near K.R. Nagar, Kannada-first, several loans including high-interest private ones). They mostly receive BELE-SAALA as Telegram messages or an AI phone call, but they may open the dashboard themselves; when they do, it must be understandable without reading much.
- **Hackathon judges and demo audience** (HACKKSHETRA 3.0, Team Khaos, Ramaiah Institute of Technology), watching the dashboard on a laptop or projector while the team presents the 3-minute run-sheet in `docs/demo-script.md`. It must impress them and read from across a room.

## Product Purpose
An AI farm-and-money advisor. Satellite crop health → harvest-income range → matched against every loan → Debt-Trap Meter and fixes → delivered to the farmer as a message (Telegram) or an AI phone call in Kannada, Hindi or English. Success: a farmer can see when their money runs out and what to do about it, and a judge understands the whole chain in three minutes.

## Positioning
"Code calculates, AI explains": every rupee comes from the forecast and cash-flow engines; the LLM only phrases and answers, and a fact-check blocks any reply containing a number that is not in the facts.

## Operating Context
- Dashboard at `/dashboard` (single file `belesaala/web/index.html`), served by FastAPI; data from `/farmers/{id}/view`.
- Live demo actions on the page: send alert, place AI call, simulate unread alert → auto-call; farmer and as-of date selectors; message language switch (kn / hi / en).
- Primary screen: laptop / projector; must still work on a phone.

## Capabilities and Constraints
- Existing features must not change: verdict, Debt-Trap Meter, 12-month crop/loan/cash calendar, fixes with savings, NDVI crop-health charts, loans table, "what he hears" messages, sent log, satellite plot map with facts, service status pills, footer source notes, toast.
- Demo farmer and loans are illustrative; the page must keep saying so.

## Brand Commitments
- Name BELE-SAALA with Kannada ಬೆಳೆ-ಸಾಲ. Trilingual content (Kannada, Hindi, English) must render well.

## Evidence on Hand
- Demo farmer data in `belesaala/data/demo.py`; no real farmer data, testimonials or metrics. Do not invent any.

## Product Principles
1. One answer first: when does the money run out, and what fixes it.
2. Plain words over jargon; a farmer should not feel buried in content.
3. Every number is calculated and traceable; the AI only speaks.
4. Works in the farmer's language.

## Accessibility & Inclusion
Low-literacy and first-time smartphone users: large type, strong contrast, icons with words, colour never the only signal. Must read on a projector.

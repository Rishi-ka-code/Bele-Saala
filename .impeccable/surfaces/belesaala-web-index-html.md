---
version: 1
slug: "belesaala-web-index-html"
primary_target: "belesaala/web/index.html"
related_targets: []
---

# Surface: farmer dashboard (/dashboard)

Mode: Operate. Audience: Karnataka smallholder farmers (Kannada-first, low reading load) and hackathon judges watching on a laptop/projector. Task: see when the money runs out, why, what fixes it, and send the farmer the message. Constraint: every existing feature and control stays; only presentation changes. Primary screen: laptop/projector, works on phone.

## Direction contract

THESIS: The dashboard is a Kannada panchanga wall calendar: the year is the organising object, and the month the money runs out is printed as a red-letter day. Refuses the category default of a grid of same-size white cards with a green accent.

OWN-WORLD: Two-colour almanac print on bright paper: ink black #1b1a17 masthead and numerals, almanac red #c8261c for red-letter months and danger, almanac blue for the after-fixes plan, leaf green for cash/kharif/safe, marigold for rabi/watch. Paper #fffefb on a cool-neutral ground. Ruled hairlines, ink rules under column heads, condensed bold Anek numerals (Latin/Kannada/Devanagari) over Noto Sans body. Adaptation: the calendar's small labels and amounts stay in Noto Sans, because Anek's small x-height is unreadable at 12-14px on a projector; Anek carries the leaf, headline, month heads and figures.

STORY: The visitor reads one answer (the red-letter month), sees the debt-trap score and where it moves after fixes, follows the year calendar, sees which fixes save how much, and sends the message in the farmer's language.

FIRST VIEWPORT: Black masthead with brand, farmer and date controls, service pills; a section rail (Overview, Year, Fixes, Loans, Field). Hero row: tear-off calendar leaf (red month, year) at left, verdict headline and one-line sub in the middle, Debt-Trap Meter at right. Below: year calendar left (full width under 1260px), sticky "What he hears" panel with Send alert as the primary action at right.

FORM: Panchanga wall calendar, position 1 of my ordered list (pick card, chosen by user over the assigned direction). seed:48149cec4a445567. Signature move: the tear-off leaf falls in on load and tears away / re-hangs when farmer or date changes; the run-out month column in the calendar is a red-letter column.

FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance

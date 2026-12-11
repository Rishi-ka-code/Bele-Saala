---
name: BELE-SAALA
description: Farm-and-money advisor dashboard, printed as a Kannada panchanga wall calendar.
colors:
  ink: "#1b1a17"
  ink-2: "#47433c"
  mute: "#69645a"
  ground: "#f1f0ec"
  paper: "#fffefb"
  well: "#f6f4ef"
  line: "#e5e1d7"
  line-2: "#cec8bb"
  red: "#c8261c"
  red-ink: "#a11d14"
  red-tint: "#fde5e0"
  blue: "#1f4fa3"
  blue-ink: "#173d80"
  blue-tint: "#e3eaf8"
  green: "#2d7a3a"
  green-deep: "#1f5c2a"
  green-tint: "#e1efdc"
  cash: "#4f8a3c"
  gold: "#e3a019"
  gold-ink: "#875600"
  gold-tint: "#fbefcf"
  summer: "#a39a86"
  summer-tint: "#ece8de"
  shell-2: "#2b2925"
  shell-ink: "#f6f3ea"
  shell-mute: "#b8b2a5"
typography:
  numeral:
    fontFamily: "Anek Latin, Anek Kannada, Anek Devanagari, Noto Sans, system-ui, sans-serif"
    fontSize: "76px"
    fontWeight: 800
    lineHeight: 0.92
    letterSpacing: "-0.01em"
    fontVariation: "'wdth' 80"
  display:
    fontFamily: "Anek Latin, Anek Kannada, Anek Devanagari, Noto Sans, system-ui, sans-serif"
    fontSize: "clamp(30px, 3vw, 42px)"
    fontWeight: 700
    lineHeight: 1.08
    letterSpacing: "-0.015em"
  headline:
    fontFamily: "Anek Latin, Anek Kannada, Anek Devanagari, Noto Sans, system-ui, sans-serif"
    fontSize: "24px"
    fontWeight: 700
    lineHeight: 1.15
    letterSpacing: "-0.01em"
  title:
    fontFamily: "Anek Latin, Anek Kannada, Anek Devanagari, Noto Sans, system-ui, sans-serif"
    fontSize: "19px"
    fontWeight: 700
    lineHeight: 1.2
  body:
    fontFamily: "Noto Sans, Noto Sans Kannada, Noto Sans Devanagari, system-ui, sans-serif"
    fontSize: "16px"
    fontWeight: 400
    lineHeight: 1.55
  lede:
    fontFamily: "Noto Sans, Noto Sans Kannada, Noto Sans Devanagari, system-ui, sans-serif"
    fontSize: "14px"
    fontWeight: 400
    lineHeight: 1.55
  label:
    fontFamily: "Noto Sans, Noto Sans Kannada, Noto Sans Devanagari, system-ui, sans-serif"
    fontSize: "12.5px"
    fontWeight: 600
    lineHeight: 1.4
rounded:
  pill: "999px"
  panel: "14px"
  control: "11px"
  leaf: "10px"
  inset: "9px"
  swatch: "2px"
spacing:
  xs: "8px"
  sm: "14px"
  md: "16px"
  lg: "22px"
  xl: "28px"
components:
  button-primary:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.shell-ink}"
    rounded: "{rounded.control}"
    padding: "11px 14px"
  button-primary-hover:
    backgroundColor: "#000000"
  button-secondary:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
    padding: "11px 14px"
  button-quiet:
    backgroundColor: "transparent"
    textColor: "{colors.ink-2}"
    rounded: "{rounded.control}"
    padding: "9px 12px"
  panel:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.ink}"
    rounded: "{rounded.panel}"
    padding: "22px 24px"
  masthead-select:
    backgroundColor: "{colors.shell-2}"
    textColor: "{colors.shell-ink}"
    rounded: "10px"
    padding: "7px 11px"
  segmented:
    backgroundColor: "{colors.well}"
    textColor: "{colors.mute}"
    rounded: "{rounded.control}"
    padding: "3px"
  segmented-selected:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.ink}"
    rounded: "8px"
    padding: "6px 12px"
  badge-trap:
    backgroundColor: "{colors.red-tint}"
    textColor: "{colors.red-ink}"
    rounded: "{rounded.pill}"
    padding: "3px 10px"
  badge-watch:
    backgroundColor: "{colors.gold-tint}"
    textColor: "{colors.gold-ink}"
    rounded: "{rounded.pill}"
    padding: "3px 10px"
  badge-safe:
    backgroundColor: "{colors.green-tint}"
    textColor: "{colors.green-deep}"
    rounded: "{rounded.pill}"
    padding: "3px 10px"
  chip-telegram:
    backgroundColor: "{colors.blue-tint}"
    textColor: "{colors.blue-ink}"
    rounded: "{rounded.pill}"
    padding: "2px 9px"
  nav-link:
    textColor: "{colors.mute}"
    padding: "12px 12px 11px"
  nav-link-active:
    textColor: "{colors.ink}"
  calendar-leaf:
    backgroundColor: "#ffffff"
    textColor: "{colors.red}"
    rounded: "{rounded.leaf}"
    width: "164px"
---

# Design System: BELE-SAALA

## Overview

**Creative North Star: "The Red-Letter Almanac"**

The dashboard is a Kannada panchanga wall calendar hung on a cool-neutral wall. The year is the organising object; the month the money runs out is printed as a red-letter day, exactly as a festival is in a village almanac. The print is two-colour: ink black carries the masthead, rules and numerals, almanac red carries the one answer and every danger. Three data inks join it only where data needs them: almanac blue for the after-fixes plan, leaf green for cash and the kharif season, marigold for rabi and "watch".

Density is moderate and legible from across a room: paper panels sit on the ground with hairline borders and a soft lift, each opened by a heading over a heavy ink rule, the way an almanac column is headed. Numerals are condensed, bold Anek in Latin, Kannada and Devanagari; reading text is Noto Sans in the same three scripts, so a Kannada farmer and a judge on a projector read the same page.

The build refuses the category default of a grid of same-size white cards with a green accent: green is one data ink among four, never the brand colour, and the hero is a tear-off calendar leaf, not a stat card.

**Key Characteristics:**
- Two-colour almanac print (ink + red) on bright paper, with blue, green and marigold as data inks only.
- A black masthead with a red bottom rule, then a frosted paper section rail.
- Paper panels headed by a 2px ink rule under the heading.
- Condensed, heavy Anek numerals; Noto Sans for reading; all three scripts first-class.
- The tear-off leaf as the signature object: it hangs in, tears away and re-hangs on change.
- Every colour signal is doubled with a word, icon or pattern.

## Colors

A printer's almanac palette: warm ink and paper, one red for the answer and for danger, and three data inks that each mean exactly one thing.

### Primary
- **Almanac Red** (red): the red-letter month on the leaf and in the calendar's run-out column, the masthead's bottom rule, the active nav underline, the hot word in the verdict headline, "short of money" hatching and the trap end of the meter. Text caret colour.
- **Deep Almanac Red** (red-ink): red used as text on paper or on red-tint (warnings, high-cost loans, trap badges, error toast background).
- **Red Wash** (red-tint): fill behind the run-out column, warning message lines and trap/poor badges.

### Secondary
- **Almanac Blue** (blue): the after-fixes plan only: the meter's after arrow and marker, the after-fixes cash line and its labels, loan-fix icon, and the focus ring.
- **Blue Ink / Blue Wash** (blue-ink, blue-tint): link text; Telegram chip and loan-fix icon tile.

### Tertiary
- **Leaf Green** (green) / **Deep Leaf** (green-deep) / **Green Wash** (green-tint): kharif season, "safe" and "good", savings figures, the "saved this year" total block, tip message lines.
- **Cash Green** (cash): cash-on-the-likely-harvest bars in the calendar.
- **Marigold** (gold) / **Marigold Ink** (gold-ink) / **Marigold Wash** (gold-tint): rabi season, "watch" and "average", the demo-data notice pill, call chip, text selection, and the focus ring inside the dark masthead. Marigold is never used as text on paper; text uses gold-ink.
- **Summer Stone** (summer, summer-tint): the dry summer season band in the calendar.

### Neutral
- **Ink** (ink): body text, headings, the 2px rule under every panel heading, the masthead (as the shell) and the primary button.
- **Ink 2** (ink-2): secondary text, verdict sub-line, legend and log text.
- **Mute** (mute): ledes, table heads, inactive nav and segmented options, notes.
- **Ground** (ground): the cool-neutral wall behind everything.
- **Paper** (paper): panels, calendar halo strokes, the selected segment.
- **Well** (well): hover rows, pills, message bubbles, the segmented track.
- **Hairline / Rule** (line, line-2): hairline dividers and panel borders; line-2 for table-head rules, button borders and the footer rule.
- **Shell** (shell-2, shell-ink, shell-mute): masthead control fills, masthead text and its muted labels.

### Named Rules
**The Red-Letter Rule.** Almanac red marks the one answer (the month the money runs out) and danger. It is not decoration: no red headings, no red buttons, no red panels.

**The One-Ink-One-Meaning Rule.** Blue means "after fixes", green means cash, kharif and safe, marigold means rabi and watch. A data ink is never borrowed for an unrelated meaning.

**The Tint-Plus-Ink Rule.** Every state chip, badge or message line pairs a wash background with the matching deep ink text and a slightly darker wash border (#f6c2b9 red, #f0d996 marigold, #c3dfbb green), and always carries a word.

## Typography

**Display Font:** Anek (Latin, Kannada, Devanagari; variable width 75–125, weight 400–800), falling back to Noto Sans
**Body Font:** Noto Sans (with Noto Sans Kannada and Noto Sans Devanagari), falling back to system-ui

**Character:** Anek is the almanac's condensed, heavy numeral and heading face; Noto Sans is the plain, highly legible reading voice. Both cover all three scripts, so no language falls back to a stranger.

### Hierarchy
- **Numeral** (800, 76px, 0.92, width 80%): the month on the tear-off leaf; 54px on phones. The only place width is condensed this far.
- **Display** (700, clamp(30px, 3vw, 42px), 1.08): the verdict headline in the hero; 25px on phones.
- **Headline** (700, 24px, 1.15): panel headings over the ink rule; 21px on phones.
- **Title** (700, 17–20px, 1.2): Anek figures inside components: fix savings (19px), crop names (20px), loan amounts (17px, 600). The "saved this year" total runs larger (800, 34px, 1).
- **Body** (400, 16px, 1.55): reading text; the verdict sub-line runs 16.5px, ledes cap at 70ch.
- **Lede** (400, 14px): one-line explanation under each panel heading, in mute.
- **Label** (600, 12.5px): table heads, badges, fact terms, small notes.

### Named Rules
**The Anek-for-Numbers Rule.** Money, months, meter labels and headings are set in Anek; sentences are set in Noto Sans. Tabular figures (`tabular-nums`) everywhere numbers sit in a column.

**The Three-Scripts Rule.** Every font stack lists the Latin, Kannada and Devanagari faces of the same family. A new font that lacks Kannada does not enter the system.

## Layout

A single centred column, max 1480px, on the ground colour, with 28px side padding and a 22px rhythm between panels and grid gaps. The sticky top block (masthead plus section rail, about 112px) offsets scroll anchors.

- **Hero row:** three columns: the leaf (auto), the verdict (fluid), the Debt-Trap Meter (360–470px) separated by a hairline left border. Hero padding 26px 30px, gap 34px.
- **Year calendar:** full width, an SVG with a 940px minimum that scrolls sideways on narrow screens, with a "swipe" hint shown only on phones.
- **Lower grid:** a fluid work column beside a 400px sticky message rail. The work column stacks pairs of panels that auto-fit at a 420px minimum.
- **Responsive:** at 1260px the meter drops below the hero across the full width; at 1100px the rail stops being sticky and moves above the work column; at 680px gaps fall to 14px, page padding to 12px, panel padding to 16px, service pills hide and action buttons stack.

Spacing steps observed: 8px (pills, legend gaps), 14px (mobile gaps, small offsets), 16px (heading-to-content, section separators), 22px (panel gap, panel padding), 28px (page side padding).

## Elevation & Depth

Paper on a wall: panels are flat paper with a hairline border and a soft, short lift that says "pinned on the ground", never floating. Depth increases only on interaction (button hover) and for transient overlays (toast).

### Shadow Vocabulary
- **Lift** (`box-shadow: 0 1px 2px rgba(27,26,23,.05), 0 6px 18px -8px rgba(27,26,23,.14)`): every panel at rest; secondary buttons on hover.
- **Lift High** (`box-shadow: 0 2px 4px rgba(27,26,23,.06), 0 14px 30px -12px rgba(27,26,23,.22)`): primary button on hover.
- **Paper Stack** (`box-shadow: 0 1px 0 #fff, 0 3px 0 -1px var(--line), 0 4px 0 -1px var(--line-2), 0 10px 22px -10px rgba(27,26,23,.35)`): the tear-off leaf only; the zero-blur edges draw the sheets of the pad beneath.
- **Toast** (`box-shadow: 0 14px 34px -10px rgba(27,26,23,.45)`): the bottom toast.

### Named Rules
**The Pinned Paper Rule.** Panels rest at Lift, never higher. Stronger shadow is a response to hover or a transient overlay.

**The Pad-Edge Exception.** Zero-blur offset edges belong to the calendar pad as a physical object (the leaf). They are not a general card style.

## Shapes

Softly rounded paper (14px panels, 11px controls, 9px inset blocks and map) against fully round pills for status (999px). Ruled lines do the structural work: a 2px ink rule under each panel heading, 1px hairlines between list rows, table rows and fact cells, a 3px red rule under the masthead and a 3px red tab under the active section. The leaf has a rounded black ring strip with two punched holes and a dashed perforation line along its top edge. Message lines are speech bubbles with a sharp top-left corner (4px 14px 14px 14px).

## Components

### Buttons
Calm, solid and tactile: a small lift on hover, a press on active.
- **Shape:** gently rounded (11px).
- **Primary (Send alert):** ink fill, shell-ink text, 600 weight, 14.5px, 11px 14px padding; hover goes to pure black with Lift High and a 1px rise. One primary per panel.
- **Secondary (Call):** paper fill, ink text, line-2 border; hover darkens the border to ink-2 and adds Lift.
- **Quiet (simulate auto-call):** transparent, dashed line-2 border, ink-2 text, 13.5px; on hover the border goes solid and the well fills.
- **Active / Busy / Disabled:** active presses down 1px with no shadow; busy draws a thin animated bar along the bottom edge; disabled drops to 50% opacity.
- **Icons:** stroked line icons (1.8px) that nudge right and tilt on hover.

### Chips and Badges
- **Badges (status):** pill, 12.5px 600, wash background, deep ink text, wash-tone border: trap/poor red, watch/average marigold, safe/good green.
- **Chips (channel log):** pill, 12px 600, no border: Telegram blue, call marigold, delivered green, default well.
- **Context pills (hero "where"):** well fill, hairline border, 13.5px ink-2 with a 15px icon; the demo notice is the marigold variant.

### Cards / Containers
- **Corner Style:** 14px.
- **Background:** paper on the ground.
- **Shadow Strategy:** Lift at rest (see Elevation & Depth).
- **Border:** 1px hairline (line).
- **Internal Padding:** 22px 24px (16px on phones).
- **Heading:** heading and lede sit over a 2px ink rule, 12px below and 16px above content.

### Inputs / Fields
- **Masthead controls (farmer select, date):** shell-2 fill, 1px border of shell-ink at 18% opacity, 10px radius, dark colour-scheme; hover raises the border to 50%. Focus ring is marigold inside the masthead.
- **Segmented language switch:** well track with hairline border and 3px padding; options are mute 14px; the selected option is a paper tile with ink 700 text and a small shadow.
- **Focus (global):** 2.5px almanac-blue outline, 2px offset.

### Navigation
- **Masthead:** ink bar with a 3px red bottom rule; brand "BELE-SAALA" in Anek 800 at 112% width beside ಬೆಳೆ-ಸಾಲ in Anek 600; live service pills with a green pulsing dot.
- **Section rail:** frosted paper (92% opacity, blur 10px) with a hairline bottom; links are 14px 600 mute; hover goes ink with a part-drawn red underline; the current section gets ink text and a full 3px red tab drawn from the centre. Scrolls sideways on phones.

### Tear-off Calendar Leaf (signature)
A 164px calendar sheet: black ring strip with two punched holes, a white sheet with a dashed perforation, a small red-ink label ("Runs out"), the month as a 76px condensed red numeral and the year in ink-2. When the money lasts, the numeral becomes a green check and the label goes deep green. On load it hangs in (rotateX from -80deg with an overshoot, 1000ms); on farmer or date change it tears off up and to the right (280ms, ease-in) and a new sheet hangs. It tilts 2.5deg on hover.

### Year Calendar (signature)
A 12-month SVG: month names in Anek, season bands (kharif green, rabi marigold, summer stone), loan payment tags (red wash with red stroke when high cost), cash bars in cash green that grow from the baseline with a per-month stagger, red hatching where money falls short, bad-to-good harvest whiskers, and the after-fixes line in blue that draws itself in. The run-out month is a red-letter column: a red-wash fill behind it, its month name in red, and a red ring that fades in around the column.

### Debt-Trap Meter
A horizontal track of three rounded segments (Safe green, Watch marigold, Trap risk red: wash fill, ink stroke at 40%) with their names below in bold. The current score slides in; when fixes move it, a blue arrow and blue marker show where it lands after fixes.

### Message Lines ("What he hears")
Speech bubbles on well with a sharp top-left corner and a leading 20px icon. Warning lines are red wash with red-ink text; tip lines are green wash; the greeting has no bubble. They rise in with a 55ms stagger.

## Do's and Don'ts

### Do:
- **Do** reserve almanac red (#c8261c) for the run-out month and danger, and pair it with a word ("Runs out", "Trap risk", "Short of money").
- **Do** head every panel with an Anek heading over a 2px ink rule and a one-line mute lede.
- **Do** set money, months and figures in Anek with tabular figures, and sentences in Noto Sans.
- **Do** use blue (#1f4fa3) only for the after-fixes plan and for focus.
- **Do** keep every font stack trilingual (Latin, Kannada, Devanagari).
- **Do** double every colour signal with a word, an icon or a pattern (hatching for shortfall, a ring for the run-out month).
- **Do** honour reduced motion: all animation and transitions switch off, and the leaf paints without hanging.
- **Do** say "illustrative" wherever demo farmer data appears.

### Don't:
- **Don't** build a grid of same-size white cards with a green accent; green is a data ink, not the brand colour.
- **Don't** use red for headings, buttons, panel fills or decoration.
- **Don't** put marigold (#e3a019) text on paper; use marigold ink (#875600).
- **Don't** lift panels above the Lift shadow at rest.
- **Don't** use zero-blur offset shadows anywhere except the tear-off pad.
- **Don't** add a display face that lacks Kannada and Devanagari, and don't set headings in the system font.
- **Don't** let colour be the only signal of status.

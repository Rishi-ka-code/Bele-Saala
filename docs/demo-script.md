# BELE-SAALA: 7-minute pitch and demo script

Team Khaos · HACKKSHETRA 3.0 · AI for Precision Agriculture · Final pitch, 12 Dec 2026

**Length: 7:00, strict.** The plan ends at **6:36**, which leaves **24 s of buffer**. About 1:36 of film, 3:30 of live demo and 1:30 of slides.
**Film:** `video/renders/same-harvest.mp4`, *"Same harvest. Different year."*, 96 s (1:36). **Do not play `same-harvest-together.mp4`**: it still shows the old harvester numbers (₹1,050 / ₹3,450 / 30 acres). The live demo shows Buy together with today's real numbers.
**Deck:** `docs/BELE-SAALA-pitch.pptx`, 12 slides. On stage we show only slides **1, 2, 10 and 12**; slides 3 to 9 and 11 are there for the judges to read and for Q&A. In presenter mode, type the slide number and press Enter to jump.
**Live server:** `https://khaosplus.xyz` (dashboard `https://khaosplus.xyz/dashboard`). Backup address, same server: `https://16-178-148-109.sslip.io` (the Telegram webhook, n8n and the ElevenLabs tools use it; that is fine). Spoken lines are written at about 140 words a minute. Practise with a stopwatch.

## Run sheet

| # | Start | End | Beat | Who speaks | Who clicks | Screen |
|---|---|---|---|---|---|---|
| 1 | 0:00 | 0:15 | Hook | Subhash | Subhash | Slide 1 |
| 2 | 0:15 | 0:40 | The problem in numbers | Chaithanya | Subhash | Slide 2 |
| 3 | 0:40 | 2:16 | **Film**, 1:36, nobody talks | (film) | Subhash presses play | `same-harvest.mp4` full screen |
| 4 | 2:16 | 3:00 | Demo A: Ramesh 90 → 49, the fixes | Subhash | Subhash | Dashboard |
| 5 | 3:00 | 4:00 | Demo B: register a farmer, field from space, he appears on the FPO register | Subhash | Subhash | `/onboard` → `/fpo` |
| 6 | 4:00 | 4:55 | Demo C: Buy together: join → order → delivery sheet → Paid cash → receipt | Subhash | Subhash; Rishi holds the iPhone | Market tab → sheet → iPhone |
| 7 | 4:55 | 5:46 | Demo D: n8n schedules, unread → AI call (call only if on time) | Rohan | Subhash; Rishi answers | n8n tab (→ dashboard) |
| 8 | 5:46 | 6:16 | Data you can check: yield model, real prices | Chaithanya | Subhash | Slide 10 |
| 9 | 6:16 | 6:36 | Close and ask | Subhash | Subhash | Slide 12 |
| | 6:36 | 7:00 | Buffer (24 s) | | | |

**Checkpoints:** leave the dashboard by **3:00**, leave `/onboard` by **4:00**, leave the market by **4:55**, be on slide 10 by **5:46**. Rishi holds the stopwatch and shows fingers (1 = on time, 2 = 15 s late, 3 = 30 s late). **At 6:40, whatever is on screen, Subhash says the close line.**

**Judging criteria, and where each is heard:** importance of the problem (beat 2, film); difference from current systems (beat 4, "nobody joins the field and the loans"); technical innovation (beats 4 and 8); efficient and creative use of AI (beats 4 and 7: code calculates, AI explains; the AI call); feasibility (beats 5 to 7, all live); application and real-world impact (beats 5, 6 and 9). Slides 3 to 9 and 11 carry the rest on paper.

---

## Before you walk on

**The night before**
- [ ] On `https://khaosplus.xyz/fpo`, **delete every test farmer** (the **Delete** button on rows that are not F001 to F003). Otherwise the 7 AM run sends them reports, and the ones without Telegram get an AI call attempt.
- [ ] Pick the field you will trace in beat 5 (a paddy or ragi field near Hunsur or K.R. Nagar): write its **centre coordinates** on a card, for example `12.29, 76.29`. Practise the trace once: paste → **Go** → zoom in → tap 4 corners.
- [ ] Pick the **test phone number** for beat 5: a team member's spare 10-digit number that is **not** a demo phone and not already registered (a number can register only once).

**15 minutes before**
- [ ] **Open `https://khaosplus.xyz/health`.** It must answer `{"ok":true,…}` with every service `true`. If it doesn't answer, use the sslip.io backup address for every link below (replace `https://khaosplus.xyz` with `https://16-178-148-109.sslip.io`).
- [ ] **Ramesh's 7 AM report:** n8n's daily run sent Ramesh (and Lakshmi) a report at 7:00. On Subhash's iPhone, tap **✅** under it, so the 15-minute check never turns it into a call.
- [ ] **Reset the demo farmers** (phone links stay):
  ```bash
  curl -X POST "https://khaosplus.xyz/demo/reset?fid=F001"
  curl -X POST "https://khaosplus.xyz/demo/reset?fid=F002"
  ```
  Each answers `{"ok":true,"reset":"F00…"}`. F001's reset also clears his alerts, tasks and memory, takes him out of every pool and gives back the demo pools.
- [ ] **Check the harvester pool:** open `https://khaosplus.xyz/pools`. The pool with `"item": "harvester"`, `"district": "Mysuru"`, `"need_month": "2025-12"` must show `"status": "open"`, `"total_qty": 18.5`, `"moq": 20`, `"member_count": 9`. The tarpaulin pool (2025-12) shows `6` of `10`. If the harvester says `"ordered"`, someone joined: reset F001 again.
- [ ] **Don't join any pool before beat 6.** Not in the market tab, not with ➕ Join in Telegram, not by replying YES to an offer after `/report`.
- [ ] **Pause n8n's 15-minute workflow** (`unread_to_call`: toggle **Active** off) for the length of the pitch, so no surprise call rings mid-pitch. Leave the 7 AM workflow active. **Switch the 15-minute one back on after the pitch.**
- [ ] **Phones:** on Subhash's iPhone (Ramesh), send `/report` to @belesaala_bot: it answers in Kannada. **Don't reply YES** to the offer at the end. Volume up, not on silent, Do Not Disturb off, charged. Then reset F001 once more (the report you just asked for is an unread alert).
- [ ] **Network:** venue Wi-Fi on the laptop, and **Rishi's phone hotspot ready** as the backup network (name and password known, tested once).

**Tabs on the laptop, in this order** (Cmd-1 … Cmd-6 in Chrome):
1. **Dashboard** `https://khaosplus.xyz/dashboard`, farmer **Ramesh**, message language **ಕನ್ನಡ**. Zoom so the Debt-Trap Meter, **What changes** and the year chart fit on one screen. Check: meter **90**, after fixes **49**.
2. **Register** `https://khaosplus.xyz/onboard` (fresh, nothing typed).
3. **FPO register** `https://khaosplus.xyz/fpo` (it refreshes itself every 8 s).
4. **Ramesh's market** `https://khaosplus.xyz/app?fid=F001` (same as the dashboard's **🛒 Farmer's market**; also `https://market.khaosplus.xyz`). Harvester card shows **18.5 / 20**. Don't press Join.
5. **Pools** `https://khaosplus.xyz/pools` (for the delivery-sheet link after the join).
6. **n8n**, logged in, on **Executions** (filter: both BELE-SAALA workflows). This morning's 07:00 run must be green.

Plus: the deck in **presenter mode on slide 1** on the projector; the film `video/renders/same-harvest.mp4` open full screen and paused on the first frame, sound to the hall speakers. Telegram Desktop logged in as Subhash, if you want the receipt on the projector; otherwise Rishi holds up the iPhone.

**Dry run in the last hour (then reset again):** beat 6 end to end (Join → sheet → **💵 Paid cash** → receipt), and beat 5 with a throw-away number. Afterwards: `curl -X POST "https://khaosplus.xyz/demo/reset?fid=F001"`, and **Delete** the throw-away farmer on `/fpo`.

---

## 1 · Hook (0:00 to 0:15) · Subhash · [Slide 1]

> "We're Team Khaos. Farm apps ask: will the crop be good? We ask: will the farmer still have money in April? A farmer can grow his best crop and still fall into debt."

*(Next slide.)*

## 2 · The problem (0:15 to 0:40) · Chaithanya · [Slide 2]

> "Half of India's farm households are in debt, about seventy-four thousand rupees each. One in five still owes informal lenders, at thirty-six percent or more. And in Karnataka, the cheaper loan already exists: a zero-percent cooperative crop loan up to five lakh. The farmer just doesn't see the trap in time. Here's Ramesh."

*(Switch to the film. Press play.)*

## 3 · The film (0:40 to 2:16) · 1:36 · [Film, full screen]

Play `video/renders/same-harvest.mp4`. Nobody talks over it.

What it shows, so you can pick up from it: Ramesh's best crop in five years; three loans (cooperative 0%, microfinance 24%, moneylender 36%) timed against his harvest; in April, at Ugadi, the money runs out ("ಮುಂದಿನ ವರ್ಷ", next year); the NSO stat (50.2% in debt); rewind to September: the satellite reads his plot, a Kannada call ("Which loan first?" → close the 36% loan with the 0% loan, ₹18,000 saved), the cooperative office, meter **90 → 49**, about **₹30,900** saved; Ugadi again, with the new dress. *"Same harvest. Different year."*

When it ends, Cmd-Tab to the **dashboard** (tab 1). Subhash starts straight away.

## 4 · Demo A: Ramesh's year (2:16 to 3:00) · Subhash · [Dashboard]

Point at each panel as you name it.

> "That was the film. This is live: Ramesh, in September.
> Sentinel-2 says his paddy is at **91% of a normal crop**. Loan payments land in January and March, and in **April** his cash goes below zero. **Debt-Trap Meter: 90. Trap.**
> **What changes**: close the 36% and 24% loans with his 0% cooperative loan, use the soil-test dose. About **₹30,900** saved, never below zero: **90 to 49**.
> Code calculates every rupee; the AI only explains it, in his language, and a fact-check blocks any number not in his facts. Banks watch the loans, apps watch the crop. Nobody joins the two for him."

*(Cmd-2, `/onboard`.)*

## 5 · Demo B: a new farmer, his field from space (3:00 to 4:00) · Subhash · [/onboard → /fpo]

1. Click **Fill a sample farmer** (top right). It fills Manjunath of Hunsur: ragi, a 24% microfinance loan, a 36% moneylender loan, household money.
2. Type the **test phone number** (10 digits).
3. In **His field, from space**, paste the coordinates from your card into the box → **Go**. Zoom in two steps. **Tap the four corners** of the field: the area in acres and the centre point appear under the map.
4. Scroll to **Consent**, tick **He agreed to this** (read the sentence aloud in one breath if time allows). Click **Register farmer**.
5. The green card shows his new id (F004 or next), his field acres and his first advice.
6. Cmd-3, `/fpo`: within 8 s he appears in the list, his field on the map, and "registered" at the top of **Activity**.

> "A farmer without a smartphone? A field agent registers him in one minute. Here's a sample farmer. His number. His field: we find it on the satellite map and tap the corners: that's the exact boundary Sentinel-2 will watch every five days. His loans, his crop, and his consent, as the DPDP Act requires. Register.
> He's assessed on today's date, with live satellite data of his own field, live mandi prices and our district yield model.
> And here, the FPO's register: every farmer, every field on one map, coloured by risk, with the live feed.
> A farmer with Telegram does the same himself: share his phone, five questions, then 'Send my field location' or mark it on the map."

*(Cmd-4, Ramesh's market.)*

## 6 · Demo C: Buy together (4:00 to 4:55) · Subhash drives · Rishi holds the iPhone

1. Point at the **Combine harvester hire** card: **18.5 / 20 acres**.
2. Press **Join** (1.5 acres is filled in). The card shows **20 / 20** and the order.
3. Cmd-5, the **Pools** tab: **Cmd-R**, then **Cmd-F** `deliver/`. Select the harvester pool's `sheet` URL, right-click → **Go to** (or copy, Cmd-T, paste, Enter).
4. On the delivery sheet, press **💵 Paid cash** on Ramesh's row.
5. Rishi holds up the iPhone: the 🧾 receipt arrives on Telegram.

> "Ramesh harvests in December and needs a combine harvester. Alone, two thousand five hundred an acre: that's the district's fixed hire rate. Nine farmers have booked eighteen and a half of the twenty acres the hiring centre needs for its group rate.
> His one and a half acres fill it: twenty of twenty. The order goes straight to the hiring centre at two thousand an acre. He saves **₹750** and pays nothing now.
> This is the hiring centre's private delivery sheet. When the machine comes, it collects **₹3,000**, cash or UPI, and taps Paid.
> Ramesh gets his receipt. Nobody pays in advance, and BELE-SAALA never touches the money."

*(Cmd-6, n8n.)*

## 7 · Demo D: it runs every morning by itself (4:55 to 5:46) · Rohan speaks, Subhash clicks

Show the n8n **Executions** list: the two BELE-SAALA workflows, this morning's **07:00** run (green), and the 15-minute runs.

> Rohan: "None of this waits for a button. n8n runs two schedules against our server. Every morning at seven: a report to every farmer who isn't safe, on Telegram, or as an AI call if he has no Telegram, plus EMI, sowing and spray-before-rain reminders. Every fifteen minutes: any Telegram alert unread for two hours becomes a phone call, one per farmer, and only with his consent. The server decides and sends; n8n is the clock the FPO can see and change without code. We paused the fifteen-minute one for this stage so it doesn't ring mid-pitch."

**Only if this beat starts by 4:45 (15 s early):** Rohan says only his first three sentences, then Cmd-1 dashboard → **Send alert** (once) → **Simulate unread alert → auto-call**. The iPhone rings in about 10 s. Rishi answers on **speaker** next to the mic, lets the agent's greeting play, says "ನಾನು ಮೊದಲು ಯಾವ ಸಾಲ ತೀರಿಸಬೇಕು?" (Which loan should I repay first?), lets it answer (close the 36% loan with the 0% loan, about ₹18,000), and **ends the call by 5:44**.

> Rohan (if the call runs): "That's what the 15-minute clock does: a two-way AI call, in Kannada, from his own numbers. You'll hear a short notice from our trial phone line first."

**If it starts after 4:45 (the normal case):** no call. Rohan: "The same button makes the call; you saw it in the film." Go to the deck.

*(Cmd-Tab to the deck. Type 10, Enter.)*

## 8 · Data you can check (5:46 to 6:16) · Chaithanya · [Slide 10]

> "Our district yield model learns from government crop statistics for every Karnataka district, with NASA rainfall. We tested it on the future: trained to 2009, predicted 2021 to 2023. Machine learning lost, 23 percent error; the simple district average won, at 19. So we ship the simple one, and the metrics are live at /model. Market prices are real retail and bulk listings."

*(Type 12, Enter.)*

## 9 · Close and ask (6:16 to 6:36) · Subhash · [Slide 12]

> "Ramesh didn't need a better harvest. He needed to see April in September. It's live today. Our ask: one FPO in Mysuru district for a season-long pilot. Banks already watch farms from space. Now the farmer can, too. Thank you."

---

## What to cut if you are running late

| Late by | At | Cut |
|---|---|---|
| 10 s or more | 3:00 (leaving the dashboard) | Drop the "Banks watch the loans…" sentence in beat 4. |
| 15 s or more | 4:00 (leaving `/onboard`) | Skip the `/fpo` tab: say "and he's already on the FPO's register" and go to the market. Drop the Telegram sentence. |
| 15 s or more | 4:55 (leaving the market) | Skip the sheet: after **Join**, say "the hiring centre gets the order with a private delivery sheet; he pays ₹3,000 at delivery and gets a receipt." |
| Any | 4:55 | **No AI call.** Beat 7 shrinks to Rohan's first three sentences (20 s). |
| 20 s or more | 5:46 | Beat 8 becomes two sentences: "The yield model was tested on the future, and the simple district average beat machine learning, 19 to 23 percent error, so we ship the simple one. Prices are real listings." |
| Always | 6:40 | Close line, whatever is on screen. Never cut the close. |

Running **early** (beat 7 starts by 4:45): place the AI call, with Rohan's short version. Nothing else is added.

## If something fails

| Problem | What to do (keep talking) |
|---|---|
| Venue Wi-Fi down | Switch the laptop to **Rishi's hotspot** (10 s). If that fails too: run beats 4 to 7 from the **screenshots** folder (one per beat, taken in the dry run) and say "this is from this morning's run". The film and slides work offline. |
| Film won't play | Subhash tells it in three lines: "Ramesh had his best crop in five years. His loans were timed against his harvest, and in April, at Ugadi, the money ran out. Seen in September, one swap to his 0% cooperative loan would have saved about thirty-one thousand rupees." Then go straight to the dashboard; you gain about 75 s, so place the AI call in beat 7. |
| Ramesh's meter isn't 90 (or the fix isn't 49) | Someone saved a plan or loan as Ramesh. Say "the numbers match the film after a reset", run the F001 reset in a terminal tab, reload. |
| `/onboard` says the phone is already registered | Change the last digit of the test number and press **Register farmer** again. |
| The map won't load (tiles) | Switch **Trace boundary** to **Just a pin**, paste the coordinates, **Go**, tap once in the middle. "With a pin, the satellite watches a square of his acres around it." |
| `/fpo` doesn't show him within 10 s | Reload once. If still not: skip it ("he's already on the FPO register") and go on. |
| Join says the group is closed or ordered | Someone joined after the reset. "This group filled this morning; here's the sheet." Open its `sheet` from the Pools tab and go on with **Paid cash**. |
| Can't find the sheet link quickly | Skip the sheet: "the hiring centre now has the order with a private delivery sheet; he pays ₹3,000 at delivery." Go to beat 7. |
| Receipt doesn't reach the phone | Reload the market tab: the card says paid ₹3,000 by cash, and **My updates** shows it. |
| n8n won't load | Rohan says the lines over the deck's slide 9 (its status box names the schedules). |
| The call doesn't ring within 20 s | "Calls go through a trial line; you heard one in the film." Move on. Don't press twice. |
| The agent answers oddly | Rishi ends the call: "It answers only from his facts." Move on. |
| The deck's source link is slow | Don't open links on stage. Read the figure with its source. |

## Q&A pointers (full answers in [`judge-qa.md`](judge-qa.md))

- **Is the forecast accurate?** District yield model tested forward in time: 19.1% error (MAPE) on 2021-23; ML lost, so the simple model ships. The farmer's own satellite health and rain adjust it. Not yet validated on real plots.
- **Are Ramesh and the others real?** Demo farmers on a fixed date (20 Sep 2025) so the story never moves. Anyone registered today is assessed live, on today's date.
- **Are prices real?** Market: real retail vs bulk listings seen 11 Dec 2026 (ragi seed still demo; bulk prices may exclude GST and freight). Crop prices: live Agmarknet, MSP as fallback.
- **Why n8n?** A cron could do it; n8n lets the FPO see, pause and change the schedule without a programmer.
- **Security?** No admin key or webhook secret is set today so judges can open everything; both are one `.env` line each.
- **Privacy?** Consent on registration (DPDP), calls only with consent, phones masked, the FPO can delete a farmer.
- **Cost?** Telegram free, a 2-minute call about ₹20, an AI answer a few paise, one small server.

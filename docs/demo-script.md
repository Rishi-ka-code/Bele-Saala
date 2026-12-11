# BELE-SAALA: 9-minute pitch and demo script

Team Khaos · HACKKSHETRA 3.0 · AI for Precision Agriculture · Final pitch, 12 Dec 2026

**Length:** 8 min 50 s (slot 8 to 9 min). About 5 min 25 s of story and explanation, including the 2:04 film, and 3 min 25 s of live demo.
**Film:** `video/renders/same-harvest-together.mp4`, the "together" cut, 123.8 s (~2:04). **Backup film:** `video/renders/same-harvest.mp4`, *"Same Harvest. Different Year."*, 96 s. **Deck:** `docs/BELE-SAALA-pitch.pptx`, 11 slides.
Times are cumulative. Spoken lines are written at about 140 words a minute; practise with a stopwatch.

| # | Time | Part | Who | Type | Slide |
|---|---|---|---|---|---|
| 1 | 0:00 to 0:20 | Opening hook | Subhash | Theory | 1 Title |
| 2 | 0:20 to 2:24 | **Play the film** (2:04) | Subhash presses play | Theory | (film, full screen) |
| 3 | 2:24 to 3:25 | The evidence, why current systems miss it, how BELE-SAALA predicts | Chaithanya | Theory | 2 → 3 → 4 |
| 4 | 3:25 to 3:40 | Project flow: the farmer's journey, three doors | Subhash | Theory | 5 |
| 5 | 3:40 to 6:05 | **Live demo** (year, fix, Telegram, call, other farmers) | Subhash drives, Rishi holds the iPhone | Demo | (dashboard + phone) |
| 6 | 6:05 to 7:05 | **Buy together**: slide, then live (join → order → delivery sheet → paid → receipt → memory) | Subhash drives, Rishi holds the iPhone | Demo | 6, then market + sheet |
| 7 | 7:05 to 7:50 | Architecture, technical innovation and use of AI, feasibility | Rohan | Theory | 7 → 8 → 9 |
| 8 | 7:50 to 8:30 | Application and real-world impact, roadmap | Rishi | Theory | 10 → 11 |
| 9 | 8:30 to 8:50 | Close | Subhash | Theory | 11 (thank you) |

**Judging criteria, and where each is said out loud:** problem innovation (§3, Chaithanya), how it differs from current systems (§3, slide 3), technical innovation (§7, slide 8), efficient and creative use of AI (§7, slide 8), feasibility (§7, slide 9), application (§6 Buy together and §8, slide 10), real-world impact (§8, slide 10).

---

## Before you walk on (15 minutes before)

- [ ] **Reset Ramesh:** open `https://16-178-148-109.sslip.io/docs` → `POST /demo/reset` → `fid` = `F001` → Execute. (Once the admin key is switched on, press **Authorize** and enter it first.) This puts Ramesh back to the seed data, clears his alerts, tasks and memory log, and **takes him out of every group purchase, so the harvester group reopens at 28.5 of 30 acres**. Phone links stay. (Or ask Subhash's Claude to do it.)
- [ ] **Check the market is ready:** open `https://16-178-148-109.sslip.io/app/me?fid=F001`. The harvester pool (`"item": "harvester"`, `"need_month": "2025-12"`) must show `"status": "open"`, `"total_qty": 28.5`, `"moq": 30`, `"member_count": 13`, `"joined": false`. If it says `"ordered"`, someone joined: reset again.
- [ ] **Phones linked:** on Subhash's iPhone send `/report` to @belesaala_bot. If it asks for a phone number, tap **Share phone number** → it says "✅ Ramesh". Same on the 2nd phone (Lakshmi) and 3rd phone (Suresh) if you will show them. `/report` now ends with an offer ("reply YES"): **don't reply YES**, it would join the group.
- [ ] **Mini App opens:** on Ramesh's phone send `/market` → tap **🛒 ಮಾರುಕಟ್ಟೆ ತೆರೆಯಿರಿ** (Open market). It must open Ramesh's market with the harvester card. **Don't press Join.** Close it.
- [ ] **Dashboard market link:** on the laptop, in the dashboard sidebar, click **🛒 Farmer's market**. It opens Ramesh's market in a new tab (`/app?fid=F001`). Leave that tab open. **Don't press Join.**
- [ ] **Delivery sheet link: know where it will appear.** The link is made only when the group fills. It is sent to the wholesaler's Telegram chat (`SUPPLIER_CHAT_ID`); if that is not set, to the FPO chat (`COORDINATOR_CHAT_ID`); and it is always in `GET /pools` (field `sheet`). Have one of these open: the wholesaler chat in Telegram Desktop, or `/docs` → `GET /pools` → **Try it out** (Authorize first if the admin key is on).
- [ ] **One full dry run of the market in the last hour:** Join (1.5 acres) → open the sheet → **💵 Paid cash** → receipt on Ramesh's phone. **Then reset Ramesh again** (first item). The old sheet link stops working after the reset; that is expected.
- [ ] **Admin key** (only once it is switched on): press **Send alert** once during the check; the dashboard asks for the key the first time and then remembers it. *Status 11 Dec: `ADMIN_KEY` is not set on the server yet, so no key is asked.*
- [ ] **Dashboard** open on the laptop: `https://16-178-148-109.sslip.io/dashboard`, farmer **Ramesh**, "As of" **20 Sep 2025**, message language **ಕನ್ನಡ**. Zoom the browser so the Debt-Trap Meter and the year chart fit on one screen.
- [ ] **Check Ramesh's meter shows 90, and 49 after the fixes.** If not, run `POST /demo/reset?fid=F001` again. **Don't run `/plan` or `/loan` from Ramesh's phone after this check**: it saves a new plan and moves the meter.
- [ ] **Deck** `docs/BELE-SAALA-pitch.pptx` open in **presenter mode on slide 1**, on the projector screen.
- [ ] **Source link tested:** on slide 2, click the link you'll open live (NSO SAS 2019) once, so it's already loaded in a browser tab.
- [ ] **Film** ready: `video/renders/same-harvest-together.mp4` (2:04), opened full screen and paused on the first frame; laptop sound goes to the hall speakers. Keep the backup `video/renders/same-harvest.mp4` (96 s) one click away.
- [ ] **Window order** (Cmd-Tab): deck → film → deck → dashboard → deck (slide 6) → market tab → delivery sheet → deck (slide 7). Practise the switches once.
- [ ] **Telegram on the projector (optional):** Telegram Desktop or web.telegram.org logged in as Subhash, so the hall sees the message and the receipt arrive. Otherwise Rishi holds the iPhone up.
- [ ] **iPhone:** volume up, not on silent, Do Not Disturb off, charged. It's the phone that rings.
- [ ] **One dry run** of the call in the last hour. You will hear Twilio's short "trial account" message first, then the agent. Warn the judges with one line (it's in the script).
- [ ] **Fallback tab** open: `http://localhost:8000/dashboard` running on the laptop (`.venv/bin/uvicorn belesaala.api:app`), in case the venue Wi-Fi fails. It shows the same numbers with no internet, and its **🛒 Farmer's market** link works offline too (the order and receipt are printed in the terminal instead of sent).

---

## 1 · Opening (0:00 to 0:20) · Subhash · [Slide 1]

> "Good morning, we're Team Khaos. Most farm tools ask one question: will the crop be good? We ask a second one: will the farmer still have money in April? Because a farmer can grow his best crop in five years and still fall into debt. Here's Ramesh."

*(Switch to the film. Press play.)*

## 2 · The film (0:20 to 2:24) · 2:04 · [Film, full screen]

Play `video/renders/same-harvest-together.mp4` full screen. Nobody talks over it.

What the judges see, so you can pick up from it:
- Ramesh has his best crop in five years, but his three loans (cooperative 0%, microfinance 24%, moneylender 36%) are timed against his harvest.
- In April, at Ugadi, the money runs out. His daughter looks at a festival dress. He says *"ಮುಂದಿನ ವರ್ಷ"* (next year).
- Stat card: "About half of India's farm households are in debt" (NSO SAS 2019: 50.2%).
- Rewind to September. With BELE-SAALA: the satellite reads his plot, a Kannada message, a Kannada call with the plan, the cooperative office, meter **90 → 49**, about **₹30,900** saved.
- **New act (1:25 to 1:53):** in the Mini App the harvester group fills, 30/30 → a call that remembers his log → the harvester is delivered and he pays ₹3,450 cash at delivery.
- Ugadi again, with the new dress. *"Same harvest. Different year."* End card: *"Banks already watch farms from space. Now the farmer can, too."*

When it ends, switch back to the deck, **slide 2**. Chaithanya starts straight away.

## 3 · Evidence, why current systems miss it, how it predicts (2:24 to 3:25) · Chaithanya

The film told the story, so don't retell it. Give the evidence and the "why".

**[Slide 2] The problem, in numbers (2:24 to 2:47)**

> "Ramesh is illustrative, but his year isn't. India's own survey, NSO 2019, found half of all farm households in debt, about seventy-four thousand rupees each."

*(Click the NSO SAS 2019 source link on the slide; let the page show for two seconds, then come back.)*

> "And his zero-percent cooperative crop loan is usually still open. He just doesn't know it, so he borrows again at thirty-six percent."

*If the slide's figures differ from these, say the slide's figures: `docs/deck-sources.md` is the reference.*

**[Slide 3] Why existing systems miss it (2:47 to 3:04)**

> "Crop advisory apps see the field, not the loans. Banks see the loans, and some watch farms by satellite, but for their own risk, not his. Nobody joins the field and the loans for the farmer, months ahead."

**[Slide 4] Our solution: See → Forecast → Match → Fix (3:04 to 3:25)**

> "Four steps, and code does every calculation.
> **See:** Sentinel-2 images of his exact plot give crop health against a normal crop.
> **Forecast:** a yield range, times mandi prices, over four thousand simulated seasons, gives a bad, likely and good income.
> **Match:** his cash, month by month, against every instalment: a Debt-Trap Meter from zero to a hundred.
> **Fix:** we test real fixes and re-run the year to prove them."

## 4 · Project flow (3:25 to 3:40) · Subhash · [Slide 5]

> "He joins by sharing his number with our Telegram bot, or a field agent registers him. Three doors: a Telegram message, a market app inside Telegram, and an AI phone call if he doesn't read. Let's go live."

*(Switch to the dashboard.)*

## 5 · Live demo (3:40 to 6:05) · Subhash drives · Demo

Rishi stands next to Subhash holding the iPhone.

**5a · Ramesh's year (3:40 to 4:10)**

Point at each panel as you name it.

> "This is Ramesh, as of September 20th.
> **Crop health from space:** his paddy is at 91% of a normal crop, a little weak.
> **The year ahead:** loan payments of fifty and sixty thousand land in January and March. In **April** his cash drops below zero, and by August he's **₹16,400 short**.
> **Debt-Trap Meter: 90 out of 100. Trap.**
> His **loans**: cooperative at 0%, microfinance at 24%, the moneylender at 36%."

**5b · The fix (4:10 to 4:30)**

Point at **What changes** and the second (indigo) line on the chart.

> "Close the 36% and 24% loans with his 0% cooperative crop loan, and use the soil-test fertiliser dose. That saves about **₹30,900**. The new line never goes below zero: **90 to 49**. Same farmer, same harvest, no new money."

**5c · Door 1: Telegram (4:30 to 4:45)**

Click **Send alert**, **once**. Show the iPhone (or Telegram on the projector).

> "He's on Telegram, so the report goes there, in Kannada: his income range, the April warning and the fixes. He presses the tick when he's read it."

*Don't press the tick, and don't press Send alert again. The next step needs this one alert, unread.*

**5d · Door 2: the phone call (4:45 to 5:50)**

> "Many farmers don't read messages. If he doesn't press the tick in two hours, BELE-SAALA calls him. The 15-minute clock is being connected with n8n, so today we press the button the clock will press."

Click **Simulate unread alert → auto-call**. The iPhone rings within about 10 seconds. Rishi answers on **speaker** and holds it to the mic.

> Subhash: "You'll hear a short trial notice from our phone provider first."

The agent opens with a short greeting and asks if it's a good time (about 10 seconds). Rishi says yes, then asks one question, in Kannada or English:

> Rishi (to the phone): "ನಾನು ಮೊದಲು ಯಾವ ಸಾಲ ತೀರಿಸಬೇಕು?" *(Which loan should I repay first?)*

The agent should answer: close the 36% moneylender loan with the 0% cooperative crop loan, saving about ₹18,000. Rishi ends the call. *If the agent offers a group purchase, Rishi says "not now": we join it on screen in §6.*

> Subhash: "A two-way AI voice agent, listening and speaking Kannada, answering only from Ramesh's own numbers."

**5e · Same engine, other farmers (5:50 to 6:05)**

Back to the dashboard. Switch the farmer drop-down to **Lakshmi**, then **Suresh**. Click **हिंदी** and **EN** as you go.

> "Same engine, other farmers. Lakshmi in Hindi: meter 59, 'watch'. Suresh in English: 14, safe. Any farmer can join through our bot, with live satellite data and today's mandi prices."

*(Switch back to the deck, slide 6.)*

## 6 · Buy together (6:05 to 7:05) · 60 s · Subhash drives · [Slide 6, then live]

**[Slide 6] Buy together: the wholesale price, paid at the doorstep (6:05 to 6:12)**

> "You saw it in the film. Here it is live: buying together, at the wholesale price, paid at the doorstep."

Cmd-Tab to the **market tab** (opened from the dashboard's **🛒 Farmer's market**; or Rishi opens it on the iPhone: `/market` → **🛒 Open market**). Point at the harvester card.

> "Ramesh harvests paddy in December and needs a combine harvester. Alone: ₹3,000 an acre. Thirteen farmers in Mysuru district have already booked 28.5 of the 30 acres the hiring centre needs for its group rate."

Press **Join** on the harvester card (1.5 acres is already filled in).

> "His 1.5 acres fill it: 30 of 30. The order goes straight to the hiring centre, at ₹2,300 an acre. He saves ₹1,050, and pays nothing now."

Cmd-Tab to the **delivery sheet** (the link from the wholesaler's Telegram message, or `sheet` in `GET /pools`).

> "This is the wholesaler's private delivery sheet. When the machine comes, he collects ₹3,450 from Ramesh, in cash or UPI, and taps Paid."

Press **💵 Paid cash** on Ramesh's row. Rishi holds up the iPhone: the 🧾 receipt arrives on Telegram.

> "Ramesh gets a receipt. Nobody pays in advance, and BELE-SAALA never touches the money. Prices are indicative; an FPO brings its own quotes."

Back to the market tab, reload, scroll to **ನನ್ನ ಸುದ್ದಿ** (My updates).

> "And it remembers: joined, ordered, paid. The next chat or call starts from here."

*(Switch back to the deck, slide 7.)*

## 7 · Architecture, innovation, feasibility (7:05 to 7:50) · Rohan

**[Slide 7] Architecture (7:05 to 7:15)**

> "One FastAPI server on AWS, deployed from GitHub on every push. Earth Engine, Agmarknet, Telegram and a Mini App, and an ElevenLabs voice agent on Twilio."

**[Slide 8] Technical innovation and use of AI (7:15 to 7:35)**

> "Our **technical innovation**: a satellite crop forecast joined to a month-by-month loan simulation, with every fix proven by re-running the year. Our **use of AI is efficient and creative**: code does the maths; AI only explains it, in three languages, by text or voice. A fact-check blocks any number not in his facts. On a call, the agent can join a group purchase or tick off a task, and it remembers what he said."

**[Slide 9] Feasibility (7:35 to 7:50)**

> "**Feasibility**: it's live today, at the address on the slide, with the market in our bot under /market, and 50 automated tests, on free public data. A message is free; a call is about twenty rupees. One part is in progress: the schedules run from the dashboard until we connect n8n."

## 8 · Application, impact, roadmap (7:50 to 8:30) · Rishi

**[Slide 10] Application and real-world impact (7:50 to 8:18)**

> "**Application:** no app to install. A Telegram chat, a market inside Telegram, or a normal phone call, in his language. FPOs and Raitha Samparka Kendras can serve thousands of farmers from one dashboard.
> **Impact:** for Ramesh, about thirty-one thousand rupees saved in a year, a debt trap seen seven months early, and one thousand and fifty rupees more on a single harvester booking."

**[Slide 11] Roadmap (8:18 to 8:30)**

> "Next: switch on the n8n schedules, a trained yield model, radar for monsoon weeks, FPO pilots with real wholesaler quotes, and an Indian number for calls."

## 9 · Close (8:30 to 8:50) · Subhash · [Slide 11, thank you]

> "Ramesh didn't need a better harvest. He needed to see April in September. Banks already watch farms from space. With BELE-SAALA, the farmer can too, months before the trap closes. Same harvest, different year. Thank you."

---

## If something fails

| Problem | What to do (keep talking) |
|---|---|
| Venue Wi-Fi down | Switch to the `localhost:8000` tab. Every panel works offline with the same numbers. Skip 5c and 5d, and say: "On a live connection this goes to his phone; here's the message." Point at **What he hears**. §6 still works from its **🛒 Farmer's market** link; the order and the receipt appear in the terminal, not on the phone. |
| Deck source links don't open | Don't wait. Read the figure aloud with its source: "NSO's Situation Assessment Survey, 2019: 50.2% of farm households are in debt." Move on. |
| New film won't play | Play the backup `video/renders/same-harvest.mp4` (96 s; you gain about 28 s, so speak a little slower; it has no Buy together scenes, so §6 carries the market alone). If neither plays, Subhash tells the story in three lines: "Ramesh had his best crop in five years. His loans were timed against his harvest, and in April, at Ugadi, the money ran out. Seen in September, one swap to his 0% cooperative loan would have saved about thirty-one thousand rupees." |
| Ramesh's meter isn't 90 (or the fix isn't 49) | The demo data drifted. Before going on: `POST /demo/reset?fid=F001` (phones stay linked). On stage: say "the numbers will match the film after a reset", and use the `localhost:8000` tab, which always starts clean. |
| The call doesn't ring within 20 s | "Calls go through a trial line, so let me show you what he hears." Point at **What he hears**, then move on to 5e. Don't press the button twice. |
| The agent answers oddly | Rishi ends the call politely: "It's answering from his facts. Let me show you those." Move on. |
| Telegram message doesn't arrive | Point at the **Sent to the farmer** panel, which shows the alert was created, then go to 5d. Don't press Send alert again. |
| Mini App doesn't open (on the phone) | Use the dashboard's **🛒 Farmer's market** tab on the projector. Or send `/market` in the chat and press **➕ Join** under the list: same result. |
| Market tab shows an error | Open `https://16-178-148-109.sslip.io/app?fid=F001` by hand. If it still fails, send `/market` on the iPhone and use **➕ Join**. |
| Join says the group is closed or the order has gone | Someone joined after the reset. Say "this group already filled this morning; here's the sheet", open the sheet from `GET /pools` and go on with **Paid cash**. Reset before the next run. |
| Delivery sheet link not at hand | `/docs` → `GET /pools` → Execute → open the `sheet` link of the harvester pool. If that is slow, skip the sheet: "the hiring centre now gets the order with a private delivery sheet", and go to the memory line. |
| Receipt doesn't reach the phone | Point at the market tab after a reload: the card says it was received and paid ₹3,450 by cash, and **My updates** shows it. |
| Film has no sound | Keep it playing; the Kannada lines are subtitled. Subhash reads the narrator's lines live (from `video/SCRIPT-same-harvest.md`). |
| Running long | Cut 5e to one sentence ("Same engine works in Hindi and English, for any farmer"), drop the memory line in §6, and Rohan skips the architecture list (slide 7 speaks for itself). |

## Likely judge questions (short answers)

More, with longer answers, in [`judge-qa.md`](judge-qa.md).

- **Is the forecast accurate?** Version 1 is a transparent rule model: health index → yield multiplier → simulated income range. We show a range, never one number. The trained model replaces only one function.
- **What if it's cloudy (monsoon)?** We use only images where over 60% of the plot is cloud-free. Sentinel-1 radar, which sees through clouds, is the next step: the code to fetch it is already written.
- **Why would a farmer trust an AI call?** It's his own cooperative's 0% loan and his own soil card, said in his language. And the AI can't invent numbers: the fact-check blocks them.
- **Is Ramesh real?** No, he's an illustrative demo farmer, but his plot outline is real, and his loans and crops match typical small farmers near Mysuru. Real farmers who sign up get live satellite data and live mandi prices.
- **Where do the slide 2 figures come from?** NSO Situation Assessment Survey 2019 (77th round), linked on the slide. The full list is in `docs/deck-sources.md`.
- **How is this different from banks or crop advisory apps?** Banks use satellite data for their own risk; advisory apps advise on the crop. We join his field to all his loans, formal and informal, and prove each fix by re-simulating his year.
- **Who holds the money in Buy together?** Nobody, in advance. When the group is full, the order goes to the wholesaler, who delivers and collects from each farmer at delivery, in cash or UPI, and marks it on his delivery sheet. BELE-SAALA never handles money.
- **Why no urea or DAP in the market?** Urea, DAP and MOP sell at a fixed MRP, so buying together doesn't lower the price. We save on them by advising fewer bags (the soil-test dose).
- **Are the market prices real?** They are indicative demo prices in `belesaala/data/catalog.py`, marked VERIFY. An FPO replaces them with its wholesaler's real quotes.
- **What's the AI actually doing?** It turns facts into speech and text in three languages, answers follow-up questions, reads voice notes and loan-card photos, and on a call can join a group or tick off a task. Maths stays in code.
- **Data privacy?** Consent for calls, own-number linking only, Telegram's signed sign-in for the Mini App, phones masked on public pages, the delivery sheet only on a private link, keys never in git.
- **Cost per farmer?** A Telegram message is free. A two-minute call costs about ₹20. A Claude answer costs a few paise.
- **Is it fully automatic today?** Not yet. The daily alerts, reminders and unread-to-call are server endpoints; the n8n schedule that calls them is being connected. Today we trigger them from the dashboard.
- **How do you know it works?** 50 automated tests, including full Telegram chat flows and the group purchase from join to payment, with no network calls; and the live system you just saw.
- **Business model?** Not validated yet. FPOs, cooperatives and NBFCs that want fewer defaults, and state agriculture departments, would pay per farmer served. We take no cut of the farmer's payment.

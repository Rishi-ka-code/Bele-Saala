# BELE-SAALA: 8½-minute pitch and demo script

Team Khaos · HACKKSHETRA 3.0 · AI for Precision Agriculture

**Length:** 8 min 30 s (slot 8 to 9 min). About 5 min 45 s of story and explanation, including the 96-second film, and 2 min 45 s of live demo.
**Film:** `video/renders/same-harvest.mp4`, *"Same Harvest. Different Year."*, 96 s. **Deck:** `docs/BELE-SAALA-pitch.pptx`, 10 slides.
Times are cumulative. Spoken lines are written at about 140 words a minute; practise with a stopwatch.

| # | Time | Part | Who | Type | Slide |
|---|---|---|---|---|---|
| 1 | 0:00 to 0:20 | Opening hook | Subhash | Theory | 1 Title |
| 2 | 0:20 to 1:56 | **Play the film** (96 s) | Subhash presses play | Theory | (film, full screen) |
| 3 | 1:56 to 3:15 | The evidence, why current systems miss it, how BELE-SAALA predicts | Chaithanya | Theory | 2 → 3 → 4 |
| 4 | 3:15 to 3:35 | Project flow: the farmer's journey, two doors | Subhash | Theory | 5 |
| 5 | 3:35 to 6:20 | **Live demo** | Subhash drives, Rishi holds the iPhone | Demo | (dashboard + phone) |
| 6 | 6:20 to 7:20 | Architecture, technical innovation and use of AI, feasibility | Rohan | Theory | 6 → 7 → 8 |
| 7 | 7:20 to 8:10 | Application and real-world impact, roadmap | Rishi | Theory | 9 → 10 |
| 8 | 8:10 to 8:30 | Close | Subhash | Theory | 10 (thank you) |

**Judging criteria, and where each is said out loud:** problem innovation (§3, Chaithanya), how it differs from current systems (§3, slide 3), technical innovation (§6, slide 7), efficient and creative use of AI (§6, slide 7), feasibility (§6, slide 8), application (§7, slide 9), real-world impact (§7, slide 9).

---

## Before you walk on (10 minutes before)

- [ ] **Reset Ramesh:** open `https://16-178-148-109.sslip.io/docs` → **Authorize** (admin key) → `POST /demo/reset` → `fid` = `F001` → Execute. Phone links stay. (Or ask Subhash's Claude to do it.)
- [ ] **Phones linked:** on Subhash's iPhone send `/report` to @belesaala_bot. If it asks for a phone number, tap **Share phone number** → it says "✅ Ramesh". Same on the 2nd phone (Lakshmi) and 3rd phone (Suresh) if you will show them.
- [ ] **Admin key entered** on the demo laptop's dashboard: press **Send alert** once during the check; it asks for the key the first time and then remembers it.
- [ ] **Dashboard** open on the laptop: `https://16-178-148-109.sslip.io/dashboard`, farmer **Ramesh**, "As of" **20 Sep 2025**, message language **ಕನ್ನಡ**. Zoom the browser so the Debt-Trap Meter and the year chart fit on one screen.
- [ ] **Check Ramesh's meter shows 90, and 49 after the fixes.** If it shows anything else, the data has drifted: run `POST /demo/reset?fid=F001` again. **Don't run `/plan` or `/loan` from Ramesh's phone after this check**: it saves a new plan and moves the meter.
- [ ] **Deck** `docs/BELE-SAALA-pitch.pptx` open in **presenter mode on slide 1**, on the projector screen.
- [ ] **Source link tested:** on slide 2, click the link you'll open live (NSO SAS 2019) once, so it's already loaded in a browser tab and you know it opens.
- [ ] **Film** ready: `video/renders/same-harvest.mp4` (96 s), opened full screen and paused on the first frame; laptop sound goes to the hall speakers. Keep the old film `video/renders/bele-saala-pitch.mp4` (66 s) one click away as a backup.
- [ ] **Window order** (Cmd-Tab): deck → film → deck → dashboard → deck. Practise the switches once.
- [ ] **Telegram on the projector (optional):** Telegram Desktop or web.telegram.org logged in as Subhash, so the hall sees the message arrive. Otherwise Rishi holds the iPhone up.
- [ ] **iPhone:** volume up, not on silent, Do Not Disturb off, charged. It's the phone that rings.
- [ ] **One dry run** of the call in the last hour. You will hear Twilio's short "trial account" message first, then the agent. Warn the judges with one line (it's in the script).
- [ ] **Fallback tab** open: `http://localhost:8000/dashboard` running on the laptop (`.venv/bin/uvicorn belesaala.api:app`), in case the venue Wi-Fi fails. It shows the same numbers with no internet.

---

## 1 · Opening (0:00 to 0:20) · Subhash · [Slide 1]

> "Good morning, we're Team Khaos. Most farm tools ask one question: will the crop be good? We ask a second one: will the farmer still have money in April? Because a farmer can grow his best crop in five years and still fall into debt. Here's Ramesh."

*(Switch to the film. Press play.)*

## 2 · The film (0:20 to 1:56) · 96 s · [Film, full screen]

Play `video/renders/same-harvest.mp4` full screen. Nobody talks over it.

What the judges see, so you can pick up from it:
- Ramesh has his best crop in five years, but his three loans (cooperative 0%, microfinance 24%, moneylender 36%) are timed against his harvest.
- In April, at Ugadi, the money runs out. His daughter looks at a festival dress. He says *"ಮುಂದಿನ ವರ್ಷ"* (next year).
- Stat card: "About half of India's farm households are in debt" (NSO SAS 2019: 50.2%).
- Rewind to September. With BELE-SAALA: the satellite reads his plot, a Kannada message, a Kannada call with the plan, the cooperative office, meter **90 → 49**, about **₹30,900** saved.
- Ugadi again, with the new dress. *"Same harvest. Different year."* End card: *"Banks already watch farms from space. Now the farmer can, too."*

When it ends, switch back to the deck, **slide 2**. Chaithanya starts straight away.

## 3 · Evidence, why current systems miss it, how it predicts (1:56 to 3:15) · Chaithanya

The film told the story, so don't retell it. Give the evidence and the "why".

**[Slide 2] The problem, in numbers (1:56 to 2:25)**

> "Ramesh is illustrative, but his year isn't. India's own survey, NSO 2019, found half of all farm households in debt, about seventy-four thousand rupees each."

*(Click the NSO SAS 2019 source link on the slide; let the page show for two or three seconds, then come back.)*

> "That's the government's own report. And the painful part: his zero-percent cooperative crop loan is usually still open. He just doesn't know it, so he borrows again at thirty-six percent."

*If the slide's figures differ from these, say the slide's figures: `docs/deck-sources.md` is the reference.*

**[Slide 3] Why existing systems miss it (2:25 to 2:47)**

> "Why does nobody catch this? Crop advisory apps see the field, not the loans. Banks see the loans, and some watch farms by satellite, but for their own risk, not his. Nobody joins the field and the loans for the farmer, months ahead. That gap is the new problem we're solving."

**[Slide 4] Our solution: See → Forecast → Match → Fix (2:47 to 3:15)**

> "Four steps, and code does every calculation.
> **See:** Sentinel-2 images of his exact plot give crop health against a normal crop.
> **Forecast:** a yield range, times mandi prices, over four thousand simulated seasons, gives a bad, likely and good income.
> **Match:** his cash, month by month, against every instalment, scored as a Debt-Trap Meter from zero to a hundred.
> **Fix:** we test real fixes and re-run the year to prove them."

## 4 · Project flow (3:15 to 3:35) · Subhash · [Slide 5]

> "Here's the farmer's journey. He joins by sharing his number with our Telegram bot, or a field agent registers him. Every morning we check his field and his money. Risk? Door one: a Telegram message in his language. Unread? Door two: an AI phone call. Let's go live."

*(Switch to the dashboard.)*

## 5 · Live demo (3:35 to 6:20) · Subhash drives · Demo

Rishi stands next to Subhash holding the iPhone.

**5a · Ramesh's year (3:35 to 4:10)**

Point at each panel as you name it.

> "This is Ramesh, as of September 20th.
> **Crop health from space:** his paddy is at 91% of a normal crop, a little weak.
> **The year ahead:** green is his cash. Loan payments of fifty and sixty thousand land in January and March. In **April** the line drops below zero, and by August he's **₹16,400 short**.
> **Debt-Trap Meter: 90 out of 100. Trap.**
> And here are his **loans**: cooperative at 0%, microfinance at 24%, the village moneylender at 36%."

**5b · The fix (4:10 to 4:32)**

Point at **What changes** and the second (indigo) line on the chart.

> "Now the fixes. Close the 36% moneylender loan and the 24% microfinance loan using his 0% cooperative crop loan, and use the soil-test fertiliser dose. That saves about **₹30,900**. The new line never goes below zero, and the meter drops from **90 to 49**. Same farmer, same harvest, no new money."

**5c · Door 1: Telegram (4:32 to 4:50)**

Click **Send alert**, **once**. Show the iPhone (or Telegram on the projector).

> "He's on Telegram, so the report goes there, in Kannada: his crop, his income range, the April warning and the fixes. He presses the tick to say he's read it."

*Don't press the tick, and don't press Send alert again. The next step needs this one alert, unread.*

**5d · Door 2: the phone call (4:50 to 6:05)**

> "But many farmers don't read messages. If he doesn't press the tick in two hours, BELE-SAALA calls him. The clock that checks every 15 minutes is being connected with n8n, so today we press the button the clock will press."

Click **Simulate unread alert → auto-call**. The iPhone rings within about 10 seconds. Rishi answers on **speaker** and holds it to the mic.

> Subhash: "You'll hear a short trial notice from our phone provider first."

Let the agent speak its Kannada opening, about 15 seconds; Rishi asks as soon as it pauses (this is the step that runs long). Then Rishi asks one question, in Kannada or English:

> Rishi (to the phone): "ನಾನು ಮೊದಲು ಯಾವ ಸಾಲ ತೀರಿಸಬೇಕು?" *(Which loan should I repay first?)*

The agent should answer: close the 36% moneylender loan with the 0% cooperative crop loan, saving about ₹18,000. Rishi ends the call.

> Subhash: "That's an AI voice agent, speaking Kannada, answering only from Ramesh's own numbers."

**5e · Same engine, other farmers (6:05 to 6:20)**

Switch the farmer drop-down to **Lakshmi**, then **Suresh**. Click the **हिंदी** and **EN** language buttons as you go.

> "Same engine, different farmers. Lakshmi in Hunsur, in Hindi: meter 59, 'watch', one costly loan worth swapping. Suresh in Srirangapatna, in English: 14, safe. Any farmer can join through our bot, with live satellite data and today's mandi prices."

*(Switch back to the deck, slide 6.)*

## 6 · Architecture, innovation, feasibility (6:20 to 7:20) · Rohan

**[Slide 6] Architecture (6:20 to 6:35)**

> "Under the hood: one FastAPI server on AWS, deployed from GitHub on every push. Earth Engine for satellite data, Agmarknet for mandi prices, Telegram for messages, and an ElevenLabs voice agent on Twilio for calls."

**[Slide 7] Technical innovation and use of AI (6:35 to 7:00)**

> "Our **technical innovation**: a satellite crop forecast joined to a month-by-month loan simulation, with every fix proven by re-running the year. Our **use of AI is efficient and creative**: code does the maths; AI only explains it, in three languages, by text or voice, and a fact-check blocks any number not in his facts. Each answer costs a few paise."

**[Slide 8] Feasibility (7:00 to 7:20)**

> "**Feasibility**: it's live today, with 24 automated tests, on free public data. A message is free; a call is about twenty rupees. Honestly, one part is in progress: the schedules. The daily alert and the 15-minute call check are built; we're connecting them to n8n so they run on their own."

## 7 · Application, impact, roadmap (7:20 to 8:10) · Rishi

**[Slide 9] Application and real-world impact (7:20 to 7:55)**

> "**Application:** the farmer needs no app. A Telegram chat or a normal phone call, in his language; he can even send a photo of his loan card. FPOs, cooperatives and Raitha Samparka Kendras can register thousands of farmers from one dashboard.
> **Real-world impact:** for Ramesh, about thirty-one thousand rupees saved in one year, and a debt trap seen seven months early. Half of India's farm households carry debt; this reaches them before the money runs out, not after."

**[Slide 10] Roadmap (7:55 to 8:10)**

> "Next: switch on the n8n schedules. Then a trained yield model as we collect labelled plots, radar for cloudy monsoon weeks, pilots with FPOs and Raitha Samparka Kendras, and an Indian number for calls."

## 8 · Close (8:10 to 8:30) · Subhash · [Slide 10, thank you]

> "Ramesh didn't need a better harvest. He needed to see April in September. Banks already watch farms from space. With BELE-SAALA, the farmer can too, months before the trap closes. Same harvest, different year. Thank you."

---

## If something fails

| Problem | What to do (keep talking) |
|---|---|
| Venue Wi-Fi down | Switch to the `localhost:8000` tab. Every panel works offline with the same numbers. Skip 5c and 5d, and say: "On a live connection this goes to his phone; here's the message." Point at **What he hears**. |
| Deck source links don't open (offline, or slow) | Don't wait. Read the figure aloud with its source: "NSO's Situation Assessment Survey, 2019: 50.2% of farm households are in debt." Move on. |
| New film won't play | Play the backup `video/renders/bele-saala-pitch.mp4` (66 s; you gain 30 s, so speak a little slower). If neither plays, Subhash tells the story in three lines: "Ramesh had his best crop in five years. His loans were timed against his harvest, and in April, at Ugadi, the money ran out. Seen in September, one swap to his 0% cooperative loan would have saved about thirty-one thousand rupees." |
| Ramesh's meter isn't 90 (or the fix isn't 49) | The demo data drifted. Before going on: `POST /demo/reset?fid=F001` (phones stay linked). On stage: say "the numbers will match the film after a reset", and use the `localhost:8000` tab, which always starts clean. |
| The call doesn't ring within 20 s | "Calls go through a trial line, so let me show you what he hears." Point at **What he hears**, then move on to 5e. Don't press the button twice. |
| The agent answers oddly | Rishi ends the call politely: "It's answering from his facts. Let me show you those." Move on. |
| Telegram message doesn't arrive | Point at the **Sent to the farmer** panel, which shows the alert was created, then go to 5d. Don't press Send alert again. |
| Film has no sound | Keep it playing; the Kannada lines are subtitled. Subhash reads the narrator's lines live (from `video/SCRIPT-same-harvest.md`). |
| Running long | Cut 5e to one sentence ("Same engine works in Hindi and English, for any farmer"), and Rohan skips the architecture list (slide 6 speaks for itself). |

## Likely judge questions (short answers)

- **Is the forecast accurate?** Version 1 is a transparent rule model: health index → yield multiplier → simulated income range. We show a range, never one number. The yield and price reference numbers come from the Karnataka package of practices and MSP; the trained model replaces only one function.
- **What if it's cloudy (monsoon)?** We use only images where over 60% of the plot is cloud-free. Sentinel-1 radar, which sees through clouds, is the next step: the code to fetch it is already written.
- **Why would a farmer trust an AI call?** It's his own cooperative's 0% loan and his own soil card, said in his language. And the AI can't invent numbers: the fact-check blocks them.
- **Is Ramesh real?** No, he's an illustrative demo farmer (the film says so), but his plot outline is real, and his loans and crops match typical small farmers near Mysuru. Real farmers who sign up get live satellite data and live mandi prices.
- **Where do the slide 2 figures come from?** Government and public sources, each linked on the slide: NSO Situation Assessment Survey 2019 (77th round) for 50.2% of farm households in debt. The full list is in `docs/deck-sources.md`.
- **How is this different from banks watching farms from space?** Banks use satellite data to judge their own risk on the farmer. We use it for the farmer: we join his field to all his loans, formal and informal, and tell him what to do, in his language, months ahead.
- **How is it different from crop advisory apps (Kisan apps, agri-advisory services)?** They advise on the crop; none run the farmer's cash against his loan schedule, and none prove a fix by re-simulating his year.
- **What's the AI actually doing, and why not let it do the maths?** It turns facts into speech and text in three languages, answers follow-up questions, reads voice notes and loan-card photos. Maths stays in deterministic code so the same inputs always give the same answer and nothing is made up.
- **Data privacy?** Consent for calls, own-number linking only, phones masked on public pages, keys never in git.
- **Cost per farmer?** A Telegram message is free. A two-minute call costs about ₹20 (Twilio plus the voice agent). A Claude answer costs a few paise.
- **Is it fully automatic today?** Not yet. Every step works, and the daily alerts, reminders and unread-to-call are server endpoints you can call now. The scheduler that calls them on a clock, n8n, is being connected; the workflow files are in the repo (`n8n/`). Today we trigger them from the dashboard.
- **Why n8n and not a cron job?** The team can see, pause and edit the schedules on a visual canvas without touching the server, and add steps later (e.g. a WhatsApp or SMS step) with no code.
- **How do you know it works?** 24 automated tests, including full Telegram chat flows, with no network calls; and the live system you just saw.
- **Business model?** FPOs, cooperatives and NBFCs that want fewer defaults, and state agriculture departments, pay per farmer served.

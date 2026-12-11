# BELE-SAALA: 7-minute pitch and demo script

Team Khaos · HACKKSHETRA 3.0 · AI for Precision Agriculture

**Split:** about 4 min 15 s of story and explanation (60%), about 2 min 45 s of live demo (40%).
The 66-second film counts as story. Times below are cumulative; practise with a stopwatch.

| # | Time | Part | Who | Type |
|---|---|---|---|---|
| 1 | 0:00 to 0:15 | Opening line | Subhash | Theory |
| 2 | 0:15 to 1:21 | **Play the film** (66 s) | Subhash presses play | Theory |
| 3 | 1:21 to 2:05 | The problem: loans timed against the harvest | Chaithanya | Theory |
| 4 | 2:05 to 2:50 | How BELE-SAALA predicts | Chaithanya | Theory |
| 5 | 2:50 to 5:35 | **Live demo** | Subhash drives, Rishi holds the phone | Demo |
| 6 | 5:35 to 6:15 | How it's built, and why you can trust the numbers | Rohan | Theory |
| 7 | 6:15 to 6:45 | Reach and what's next | Rishi | Theory |
| 8 | 6:45 to 7:00 | Close | Subhash | Theory |

---

## Before you walk on (10 minutes before)

- [ ] **Reset the demo:** open `https://16-178-148-109.sslip.io/docs` → `POST /demo/reset` → Execute. (Or ask Subhash's Claude to do it.)
- [ ] **Link the phones again** (a reset clears links): on Subhash's iPhone open @belesaala_bot → `/start` → **Share phone number** → it says "✅ Ramesh". Do the same on the 2nd phone (Lakshmi) and 3rd phone (Suresh) if you will show them.
- [ ] **Dashboard** open on the laptop: `https://16-178-148-109.sslip.io/dashboard`, farmer **Ramesh**, "As of" **20 Sep 2025**, message language **ಕನ್ನಡ**. Zoom the browser so the Debt-Trap Meter and the year chart fit on one screen.
- [ ] **Film** ready: `video/renders/bele-saala-pitch.mp4`, opened full screen and paused on the first frame; laptop sound goes to the hall speakers.
- [ ] **Telegram on the projector (optional):** Telegram Desktop or web.telegram.org logged in as Subhash, so the hall sees the message arrive. Otherwise Rishi holds the iPhone up.
- [ ] **iPhone:** volume up, not on silent, Do Not Disturb off, charged. It's the phone that rings.
- [ ] **One dry run** of the call in the last hour. You will hear Twilio's short "trial account" message first, then the agent. Warn the judges with one line (it's in the script).
- [ ] **Fallback tab** open: `http://localhost:8000/dashboard` running on the laptop (`.venv/bin/uvicorn belesaala.api:app`), in case the venue Wi-Fi fails. It shows the same numbers with no internet.

---

## 1 · Opening (0:00 to 0:15) · Subhash · Theory

> "Good morning. We're Team Khaos. A farmer can have a good harvest and still fall into debt, because the loan payments fall in the wrong month. Here is one farmer's year."

*(Press play.)*

## 2 · The film (0:15 to 1:21) · 66 s · Theory

Play `video/renders/bele-saala-pitch.mp4` full screen. Nobody talks over it.

What the judges see, so you can pick up from it: Ramesh's two acres near Mysuru, three loans (0%, 24%, 36%), money running out in **April**, BELE-SAALA reading his field from space and calling him in Kannada with a plan, ending on *"Banks already watch farms from space. Now the farmer can, too."*

When it ends, switch to the dashboard tab, but don't explain it yet. Chaithanya talks first.

## 3 · The problem (1:21 to 2:05) · Chaithanya · Theory

> "What you just saw is the gap we're solving. Lenders know a farmer's loans, but not his field. Agronomists know his field, but not his loans. Nobody puts the two together, so nobody sees the month the money runs out until it's already gone.
>
> And when that happens, the cheapest way out, the 0% crop loan from his own cooperative, is usually still open to him. He just doesn't know it, so he borrows again from the moneylender at 36%.
>
> BELE-SAALA puts the field and the loans in one place, months ahead, and tells the farmer in his own language, on Telegram if he's online and by a phone call if he isn't."

## 4 · How it predicts (2:05 to 2:50) · Chaithanya · Theory

> "Four steps, and every number is calculated by code, not guessed by an AI.
>
> **See.** We read Sentinel-2 satellite images of his exact plot through Google Earth Engine and measure crop health, NDVI, against a normal crop at the same stage.
>
> **Forecast.** Crop health turns into a yield range. Yield times the mandi price range, with 4,000 simulated seasons, gives his harvest income: a bad, likely and good case.
>
> **Match.** We simulate his cash month by month for the next 12 months against every loan instalment, and score a Debt-Trap Meter from 0 to 100.
>
> **Fix.** Then we test real fixes, like moving costly loans into the 0% crop loan or using the soil-test fertiliser dose, and re-run the whole year to prove they work. Let me show you."

## 5 · Live demo (2:50 to 5:35) · Subhash drives · Demo

Rishi stands next to Subhash holding the iPhone.

**5a · Ramesh's year (2:50 to 3:30)**

Point at each panel as you name it.

> "This is Ramesh, as of September 20th.
> **Crop health from space:** his paddy is at 91% of a normal crop, a little weak. Sugarcane is healthy.
> **The year ahead:** green is his cash, month by month. Harvest money comes in December and March, but loan payments of fifty and sixty thousand land in January and March. In **April** the line drops below zero, and by August he's **₹16,400 short**.
> **Debt-Trap Meter: 90 out of 100. Trap.**
> And here are his **loans**: cooperative at 0%, microfinance at 24%, the village moneylender at 36%."

**5b · The fix (3:30 to 3:55)**

Point at **What changes** and the second (indigo) line on the chart.

> "Now the fixes. Close the 36% moneylender loan and the 24% microfinance loan using his 0% cooperative crop loan, and use the soil-test fertiliser dose. That saves about **₹30,900**. The new line never goes below zero, and the meter drops from **90 to 49**. Same farmer, same harvest, no new money."

**5c · Door 1: Telegram (3:55 to 4:20)**

Click **Send alert**. Show the iPhone (or Telegram on the projector).

> "He's on Telegram, so the report goes there, in Kannada: his crop, his income range, the April warning and the fixes. He presses the tick to say he's read it."

*Don't press the tick. The next step needs the alert unread.*

**5d · Door 2: the phone call (4:20 to 5:15)**

> "But many farmers don't read messages, or have no data that week. If he doesn't press the tick in two hours, BELE-SAALA calls him. The escalation logic is built into our server; the clock that checks every 15 minutes is the part we're connecting right now, with n8n. So today we press the button that the clock will press.

Click **Simulate unread alert → auto-call**. The iPhone rings within about 10 seconds. Rishi answers on **speaker** and holds it to the mic.

> Subhash: "You'll hear a short trial notice from our phone provider first."

Let the agent speak its Kannada opening, about 15 seconds. Then Rishi asks one question, in Kannada or English:

> Rishi (to the phone): "ನಾನು ಮೊದಲು ಯಾವ ಸಾಲ ತೀರಿಸಬೇಕು?" *(Which loan should I repay first?)*

The agent should answer: close the 36% moneylender loan with the 0% cooperative crop loan, saving about ₹18,000. Rishi ends the call.

> Subhash: "That's an AI voice agent, speaking Kannada, answering only from Ramesh's own numbers."

**5e · Same engine, other farmers (5:15 to 5:35)**

Switch the farmer drop-down to **Lakshmi**, then **Suresh**. Click the **हिंदी** and **EN** language buttons as you go.

> "Same engine, different farmers. Lakshmi in Hunsur, in Hindi: meter 59, 'watch', with one costly microfinance loan worth swapping. Suresh in Srirangapatna, in English: meter 14, safe. And any farmer can join by sharing his number with our Telegram bot. For him we use live satellite data and today's mandi prices."

## 6 · How it's built, and trust (5:35 to 6:15) · Rohan · Theory

> "Under the hood: one Python FastAPI server on AWS, deployed automatically from GitHub on every push. Google Earth Engine for satellite data, data.gov.in Agmarknet for mandi prices, Telegram for messages, an ElevenLabs voice agent on a Twilio number for calls, and Claude for answering farmers' questions.
>
> One piece is still being connected: the schedules. The 7 AM daily alert, the EMI and sowing reminders, and the unread-to-call check every 15 minutes are already built as protected server endpoints. We're wiring them to n8n, a workflow scheduler, so they run on their own. Until then, we trigger them from the dashboard, as you saw.
>
> Trust is built in. The AI never calculates. It only rephrases numbers our engines produced, and a fact-check blocks any reply with a rupee amount or percentage that isn't in the farmer's facts. A farmer's chat links only when he shares his own number, phone numbers are masked on the public dashboard, and the calls happen only with consent."

## 7 · Reach and what's next (6:15 to 6:45) · Rishi · Theory

> "The farmer needs no app and no smartphone skills: a Telegram chat, or a normal phone call, in Kannada, Hindi or English. He can send a voice note or a photo of his loan card, and we read it.
>
> Next: first, switching on the n8n schedules, so alerts and calls go out every morning on their own. Then a trained yield model in place of today's transparent rules, as we collect labelled plots; working with FPOs and Raitha Samparka Kendras to register farmers; and an Indian phone number for the calls."

## 8 · Close (6:45 to 7:00) · Subhash · Theory

> "Banks already watch farms from space. With BELE-SAALA, the farmer can too, months before the trap closes. Thank you."

---

## If something fails

| Problem | What to do (keep talking) |
|---|---|
| Venue Wi-Fi down | Switch to the `localhost:8000` tab. Every panel works offline with the same numbers. Skip 5c and 5d, and say: "On a live connection this goes to his phone; here's the message." Point at **What he hears**. |
| The call doesn't ring within 20 s | "Calls go through a trial line, so let me show you what he hears." Point at **What he hears**, then move on to 5e. Don't press the button twice. |
| The agent answers oddly | Rishi ends the call politely: "It's answering from his facts. Let me show you those." Move on. |
| Telegram message doesn't arrive | Point at the **Sent to the farmer** panel, which shows the alert was created, then go to 5d. |
| Film has no sound | Keep it playing. Subhash reads the film's lines live (from `video/SCRIPT.md`). |

## Likely judge questions (short answers)

- **Is the forecast accurate?** Version 1 is a transparent rule model: health index → yield multiplier → simulated income range. We show a range, never one number. The yield and price reference numbers come from the Karnataka package of practices and MSP; the trained model replaces only one function.
- **What if it's cloudy (monsoon)?** We use only images where over 60% of the plot is cloud-free. Sentinel-1 radar, which sees through clouds, is the next step: the code to fetch it is already written.
- **Why would a farmer trust an AI call?** It's his own cooperative's 0% loan and his own soil card, said in his language. And the AI can't invent numbers: the fact-check blocks them.
- **Data privacy?** Consent for calls, own-number linking only, phones masked on public pages, keys never in git.
- **Cost per farmer?** A Telegram message is free. A two-minute call costs about ₹20 (Twilio plus the voice agent). A Claude answer costs a few paise.
- **Is it fully automatic today?** Not yet. Every step works, and the daily alerts, reminders and unread-to-call are server endpoints you can call now. The scheduler that calls them on a clock, n8n, is being connected; the workflow files are in the repo (`n8n/`). Today we trigger them from the dashboard.
- **Why n8n and not a cron job?** The team can see, pause and edit the schedules on a visual canvas without touching the server, and add steps later (e.g. a WhatsApp or SMS step) with no code.
- **Business model?** FPOs, cooperatives and NBFCs that want fewer defaults, and state agriculture departments, pay per farmer served.

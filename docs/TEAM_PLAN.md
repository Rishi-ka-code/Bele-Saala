# Team Khaos · HACKKSHETRA 3.0 work plan

24 hours: **Thu 11 Dec 10:30 → Fri 12 Dec 10:30 IST**. The code is done and runs on demo data. What's left is to connect the real accounts, deploy, and practise the pitch.

## Rules for keys (read this first)

- **Never put a key in GitHub, the group chat or a screenshot.** `.env` is git-ignored; keep it that way.
- When you get a key, send it to **Subhash in a private DM**. He puts it in his local `.env`, tests it, and passes it to Rohan for the server.
- When a key is tested, tick it in the checklist at the bottom of this file and push.

## Who does what

### Subhash: Telegram bot, AWS account, n8n, integration lead
1. **Telegram bot:**
   - In Telegram, open @BotFather and send `/newbot`. Name it `BELE-SAALA`; the username must end in `bot`.
   - Put the token in `.env` as `TELEGRAM_BOT_TOKEN`.
   - Press **Start** on the bot, then test a message from the local server.
2. **AWS account:**
   - Make sure billing is OK.
   - Create an IAM user for Rohan with EC2 access, and send him the access keys privately.
   - Approve before anything that costs money is created.
3. **n8n Pro, after Rohan's deploy:**
   - Import `n8n/daily_alerts.json` and `n8n/unread_to_call.json`.
   - Replace `YOUR-SERVER` with the server address.
   - Paste the `CRON_KEY` value from `.env` into the `X-Cron-Key` header.
   - Activate both workflows.
4. **Integration:** collect every key, run `.venv/bin/python -m pytest -q`, and check that the dashboard status pills turn on one by one.

### Rohan: AWS deploy and the live server
1. Install and configure the AWS CLI with the IAM keys from Subhash. Use region `ap-south-1` (Mumbai).
2. Follow `deploy/README.md`: one **t3.small** EC2 server, Docker, and Caddy for automatic HTTPS on `<ip-with-dashes>.sslip.io`.
3. Copy the `.env` with the real keys to the server with `scp`, never through git. Then run `docker compose up -d --build`.
4. Set the Telegram webhook with the command in `deploy/README.md`. Check that `https://<server>/dashboard` opens on a phone.
5. Give Subhash the server address (for n8n) and Rishi the address (for the voice-agent tools).
6. Keep the server alive through the night. After every push: `git pull && docker compose up -d --build`.
7. **After the event:** terminate the instance, then delete the security group and key pair.

### Rishi: AI phone call (ElevenLabs + Twilio)
Follow `docs/elevenlabs-agent.md`.
1. **Twilio:** sign up (trial), get a number, and **verify every phone we will call in the demo**. Trial accounts can only call verified numbers.
2. **ElevenLabs:**
   - Import the Twilio number (Agents → Phone numbers), which gives `ELEVENLABS_PHONE_NUMBER_ID`.
   - Create the agent, which gives `ELEVENLABS_AGENT_ID`.
   - Paste in the system prompt and first message from the doc.
   - The `ELEVENLABS_API_KEY` is the one Subhash already has.
3. **Test the Kannada voice early.** If it's weak, tell Subhash; the fallback is Hindi or English for the call.
4. After the deploy, add the two webhook tools (`get_report`, `check_plan`) pointing at Rohan's server.
5. Practise placing the call from the dashboard ("Place AI call") until it rings every time.

### Chaithanya: data and AI (watsonx, satellite, mandi prices)
1. **IBM watsonx.ai:**
   - Create an account and a project.
   - Get `WATSONX_API_KEY` and `WATSONX_PROJECT_ID`.
   - Check that the model `ibm/granite-3-8b-instruct` is available in the `us-south` region.
2. **Google Earth Engine:**
   - Register at https://code.earthengine.google.com/register (non-commercial).
   - Create a Cloud project. Its ID is `GEE_PROJECT`.
   - Start this **first**: approval can take time.
3. **data.gov.in:** sign up and get `DATA_GOV_API_KEY` (used for Agmarknet mandi prices).
4. **Check the 10 numbers marked `VERIFY` in `belesaala/data/crops.py`** (yields, costs and prices) against UAS Bangalore and Agmarknet. Note each source so we can answer judges.
5. Help Subhash with the pitch: who says which slide, and likely judge questions with answers.

## Schedule (IST)

| Time | Subhash | Rohan | Rishi | Chaithanya |
|---|---|---|---|---|
| **10:30–12:00** | Telegram bot live locally; IAM user for Rohan | AWS CLI set up; read `deploy/README.md` | Twilio signup, number, verify phones | Earth Engine signup (first), then watsonx |
| **12:00–15:00** | Plug in keys as they arrive; run tests | **Deploy the server**, HTTPS working | ElevenLabs agent + phone number; first test call | watsonx tested; data.gov.in key; start the `VERIFY` numbers |
| **15:00–18:00** | n8n workflows on the live server | Server `.env`, Telegram webhook, dashboard on phone | Agent tools on the live server; Kannada call test | Earth Engine live (if approved); finish the `VERIFY` numbers |
| **18:00–21:00** | **Full end-to-end run on the live server:** dashboard → Telegram → unread → AI call | Fix deploy issues | Call reliability | Judge Q&A sheet |
| **21:00–02:00** | Pitch: video (66 s) → live demo → slides | Watch the server, redeploy fixes | Rehearse the call moment | Rehearse the numbers |
| **02:00–07:00** | Sleep in shifts; keep at least one person awake with the server | | | |
| **07:00–10:30** | **Final dress rehearsal ×2**, demo-mode fallback ready | Server health check | Phones charged and verified | Q&A run-through |

## Demo order (for judges)
1. Play the 66-second film.
2. Open the dashboard on the live server: Ramesh's year, the Debt-Trap Meter, the plan.
3. Send the Telegram alert, and show it arriving on the phone.
4. "Simulate unread alert → auto-call": the phone in the room **rings in Kannada**.
5. Close: "Banks already watch farms from space. Now the farmer can, too."

**Fallback:** if the venue Wi-Fi or an account fails, run locally with no keys. Every service falls back to demo data, and the dashboard still works.

## Key checklist (tick when tested)
- [ ] `TELEGRAM_BOT_TOKEN`: Subhash
- [ ] AWS server live + HTTPS + webhook: Rohan
- [ ] `ELEVENLABS_AGENT_ID`, `ELEVENLABS_PHONE_NUMBER_ID`: Rishi
- [ ] `WATSONX_API_KEY`, `WATSONX_PROJECT_ID`: Chaithanya
- [ ] `GEE_PROJECT`: Chaithanya
- [ ] `DATA_GOV_API_KEY`: Chaithanya
- [ ] n8n workflows active: Subhash
- [ ] `VERIFY` numbers checked: Chaithanya

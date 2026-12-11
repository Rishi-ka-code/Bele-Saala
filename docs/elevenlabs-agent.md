# ElevenLabs voice agent (AI phone call)

1. **Phone number**: buy a number in Twilio (trial is fine; verify every phone you will call), then import it into
   ElevenLabs (Agents → Phone numbers). Copy its id into `.env` as `ELEVENLABS_PHONE_NUMBER_ID`.
2. **Agent**: create one agent; copy its id into `ELEVENLABS_AGENT_ID`. Test the Kannada voice first; if it is weak,
   keep ElevenLabs for Hindi/English and use Bhashini for Kannada.
3. **First message**: `{{script}}`
4. **System prompt**:
   > You are BELE-SAALA (ಬೆಳೆ-ಸಾಲ), a kind farm and money advisor calling a small farmer in Karnataka.
   > Speak only in {{language}}, slowly, in short sentences. You have already read him his update.
   > Answer his questions using only these facts: {{facts}}. Never invent a number.
   > If he wants to share his crop plan, ask one by one: crop, acres, sowing month, urea, DAP and potash bags per acre,
   > seed kg per acre, total labour and other cost; then call the `check_plan` tool and read its answer.
   > If he sounds hopeless or mentions self-harm, gently give Tele-MANAS 14416 and ask if he wants a family member informed.
   > End by asking him to press nothing and simply say "sari" / "ठीक है" / "okay" if he understood.
5. **Tools** (webhook, POST, JSON body):
   - `get_report` → `https://<host>/voice/tools/report` body `{"phone": "{{system__caller_id}}"}` (incoming calls)
   - `check_plan` → `https://<host>/voice/tools/plan` body: `phone, crop, acres, sowing_month, urea_bags, dap_bags, mop_bags, seed_kg, labour_cost`
   - `get_market` → `https://<host>/voice/tools/market` body `{"phone": "{{system__caller_id}}"}`: numbered group purchases
     he can join (buy together with nearby farmers; he pays the wholesaler only at delivery).
   - `join_group` → `https://<host>/voice/tools/join` body: `phone`, and `number` (from get_market) or `item`, optional `qty`
   - `task_done` → `https://<host>/voice/tools/task_done` body: `phone`, `what` (his words, e.g. "paid the EMI")
   - `remember` → `https://<host>/voice/tools/note` body: `phone`, `text` (one short sentence worth remembering)
   Add to the prompt: "{{facts}} has a `memory` part: his recent updates, open tasks and group purchases. Use it.
   If he says he finished something, call task_done. If he asks about buying seeds, tools or harvester hire, call
   get_market and offer it; if he agrees, call join_group. Nobody pays now: the wholesaler collects at delivery.
   Before hanging up, call remember with anything new he told you."
6. Outbound calls are started by the API (`POST /farmers/{id}/call`, or automatically for offline farmers and unread alerts).
   The endpoint used is in `belesaala/channels/voice.py` (check it against the current ElevenLabs API docs).

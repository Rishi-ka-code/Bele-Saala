# ElevenLabs voice agent (AI phone call)

ElevenLabs' native Twilio integration carries the call audio both ways (Twilio media stream → speech
recognition → LLM → voice → back to the phone). We configure the agent and start each call.

1. **Phone number**: buy a number in Twilio (trial is fine; verify every phone you will call), then import it into
   ElevenLabs (Channels → Telephony → Import number → From Twilio). Copy its id into `.env` as `ELEVENLABS_PHONE_NUMBER_ID`.
2. **Agent**: create one agent; copy its id into `ELEVENLABS_AGENT_ID`. Pick the voice in the dashboard.
3. **Tools** (webhook, POST, JSON body). Send `farmer_id` too: on an outbound call the caller id is our own number.
   - `get_report` → `https://<host>/voice/tools/report` body `{"farmer_id": "{{farmer_id}}", "phone": "{{system__caller_id}}"}`
   - `check_plan` → `https://<host>/voice/tools/plan` body: `farmer_id, phone, crop, acres, sowing_month, urea_bags, dap_bags, mop_bags, seed_kg, labour_cost`
   - `get_market` → `https://<host>/voice/tools/market` body `{"farmer_id": "{{farmer_id}}", "phone": "{{system__caller_id}}"}`:
     numbered group purchases he can join (buy together with nearby farmers; he pays the wholesaler only at delivery).
   - `join_group` → `https://<host>/voice/tools/join` body: `farmer_id`, `phone`, and `number` (from get_market) or `item`, optional `qty`
   - `task_done` → `https://<host>/voice/tools/task_done` body: `farmer_id`, `phone`, `what` (his words, e.g. "paid the EMI")
   - `remember` → `https://<host>/voice/tools/note` body: `farmer_id`, `phone`, `text` (one short sentence worth remembering)
   What the agent does with these tools is in the prompt in `belesaala/channels/voice.py`.
4. **Make it a two-way phone agent** (on the server, where `.env` has the keys):
   ```bash
   python scripts/voice_agent.py check    # what is wrong + what the last calls actually heard
   python scripts/voice_agent.py fix      # backs up the config to var/, then fixes it
   ```
   `fix` sets: a voice model that speaks Kannada (`eleven_v4_turbo`),
   the per-call **Language** override (so the agent *listens* in the farmer's language, not only speaks it),
   patient turn-taking, interruptions, the `end_call` tool, and the conversational prompt and first message
   from `belesaala/channels/voice.py` (`PROMPT`, `FIRST_MESSAGE`). Edit the prompt there, not in the dashboard;
   `fix` overwrites the dashboard copy. Voice, LLM, tools and audio format are kept: the native Twilio import
   handles the phone line (ElevenLabs asks for μ-law 8 kHz only on the register-call route; use `fix --ulaw` there).
5. **Test it**: `POST /farmers/<id>/call` to your own verified phone, answer, ask a question in Kannada
   ("ಯಾವ ತಿಂಗಳು ಹಣ ಕಡಿಮೆ?"), interrupt once, then `python scripts/voice_agent.py calls 1`.
   A working call shows `user:` turns with your words and agent turns answering them.

Each outbound call (`POST /farmers/{id}/call`, offline farmers, unread alerts) sends: `opening` (greeting +
"is this a good time?"), `script` (the update, numbered, told one point at a time), `facts` (the only numbers
the agent may use), `language`, `farmer_id`, `farmer_name`.

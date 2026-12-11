"""Settings from environment / .env. Every external service is optional: when its
key is missing the app falls back to demo data so the pipeline always runs."""
from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _load_dotenv() -> None:
    env = ROOT / ".env"
    if not env.exists():
        return
    for line in env.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


_load_dotenv()
get = lambda k, d="": os.environ.get(k, d)

GEE_PROJECT = get("GEE_PROJECT")
GEE_KEY_FILE = get("GEE_KEY_FILE") or str(ROOT / "secrets" / "gee-key.json")   # service-account JSON (never in git)                       # Google Cloud project registered for Earth Engine
DATA_GOV_API_KEY = get("DATA_GOV_API_KEY")             # data.gov.in (Agmarknet prices)
TELEGRAM_BOT_TOKEN = get("TELEGRAM_BOT_TOKEN")
TELEGRAM_BOT_USERNAME = get("TELEGRAM_BOT_USERNAME", "belesaala_bot")   # for t.me links on the onboarding page
ELEVENLABS_API_KEY = get("ELEVENLABS_API_KEY")
ELEVENLABS_AGENT_ID = get("ELEVENLABS_AGENT_ID")
ELEVENLABS_PHONE_NUMBER_ID = get("ELEVENLABS_PHONE_NUMBER_ID")   # Twilio number imported into ElevenLabs
WATSONX_API_KEY = get("WATSONX_API_KEY")
WATSONX_PROJECT_ID = get("WATSONX_PROJECT_ID")
WATSONX_URL = get("WATSONX_URL", "https://us-south.ml.cloud.ibm.com")
WATSONX_MODEL = get("WATSONX_MODEL", "ibm/granite-3-8b-instruct")
ANTHROPIC_API_KEY = get("ANTHROPIC_API_KEY")         # if set, Claude answers free questions instead of watsonx
ANTHROPIC_MODEL = get("ANTHROPIC_MODEL") or "claude-haiku-5-5"   # cheap + fast; claude-sonnet-5-5 for better Kannada
LLM_PROVIDER = (get("LLM_PROVIDER") or "auto").strip().lower()   # claude | watsonx | auto (Claude if its key is set)
ESCALATE_AFTER_MIN = int(get("ESCALATE_AFTER_MIN", "120"))     # unacknowledged alert -> AI call
CRON_KEY = get("CRON_KEY")                             # if set, n8n must send it as X-Cron-Key on the schedule endpoints
N8N_WEBHOOK_URL = get("N8N_WEBHOOK_URL")               # n8n Webhook node URL: events (registered, group full, paid) go there
N8N_WEBHOOK_KEY = get("N8N_WEBHOOK_KEY")               # optional: sent as X-BeleSaala-Key so n8n can check the sender
ADMIN_KEY = get("ADMIN_KEY")                           # if set, dashboard buttons + demo/write routes need X-Admin-Key
TELEGRAM_WEBHOOK_SECRET = get("TELEGRAM_WEBHOOK_SECRET")   # if set, Telegram must send it (setWebhook secret_token)
VAR = Path(get("VAR_DIR", str(ROOT / "var")))
VAR.mkdir(exist_ok=True)
STATE_FILE = Path(get("STATE_FILE", str(VAR / "state.json")))
FARMERS_FILE = Path(get("FARMERS_FILE", str(VAR / "farmers.json")))
DB_FILE = Path(get("DB_FILE", str(VAR / "belesaala.db")))   # SQLite: per-farmer memory, tasks, group purchases
COORDINATOR_CHAT_ID = get("COORDINATOR_CHAT_ID")   # FPO / sangha leader's Telegram chat: told when a pool fills, is paid...
SUPPLIER_CHAT_ID = get("SUPPLIER_CHAT_ID")         # demo wholesaler's Telegram: gets each full pool's order + delivery-sheet link
MARKET_URL = get("MARKET_URL")   # e.g. https://market.<host>/app; Telegram's "Open market" button. Default PUBLIC_URL/app
APP_BROWSER_DEMO = (get("APP_BROWSER_DEMO") or "true").lower() in ("1", "true", "yes")   # /app?fid=F001 outside Telegram (demo farmers only)
DEMO_DATE = get("DEMO_DATE", "2025-09-20")            # dashboard default "today" (mid-season story); "" = real today
PUBLIC_URL = get("PUBLIC_URL", "http://localhost:8000")
def _phone(v: str, default: str) -> str:
    """'+91 98765 43210', '919876543210', '9876543210' -> '+919876543210' (calls need E.164)."""
    d = "".join(c for c in (v or "") if c.isdigit())
    if len(d) == 10:
        d = "91" + d
    return "+" + d if len(d) >= 11 else default


DEMO_PHONE = _phone(get("DEMO_PHONE"), "+910000000000")     # Ramesh (Kannada, danger)
DEMO_PHONE_2 = _phone(get("DEMO_PHONE_2"), "+910000000002")   # Lakshmi (Hindi, watch)
DEMO_PHONE_3 = _phone(get("DEMO_PHONE_3"), "+910000000003")   # Suresh (English, safe)
OPEN_SIGNUP = (get("OPEN_SIGNUP") or "true").lower() in ("1", "true", "yes")   # unknown numbers can register in Telegram   # demo phone: links Telegram (share contact) and gets the AI call

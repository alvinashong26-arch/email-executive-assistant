Here is the complete `README.md` text wrapped cleanly in a single code block. You can hit the **"Copy"** button in the top right corner of the block to grab everything at once!

```markdown
# AI-Powered Email Executive Assistant (Human-in-the-Loop)

An autonomous AI email triaging and assistant agent built with Python. The agent monitors a Gmail inbox for unread messages, leverages large language models (via OpenRouter) to evaluate priority and draft professional contextual replies, and routes actionable alerts to a Telegram bot. 

Featuring a robust **Dynamic Human-in-the-Loop Oversight Engine**, the agent pauses for natural language instructions via Telegram before modifying email states, allowing the user to dictate rules dynamically (e.g., *"Approve all except everything related to school"*).

## 🚀 Key Features

* **Autonomous Gmail Ingestion:** Securely connects to the Google Gmail API using OAuth 2.0 to scan for incoming unread traffic.
* **Intelligent Priority Triage:** Uses open-weight LLMs (`openrouter/free`) to filter out spam, promotional alerts, or low-priority items using a definitive `IGNORE` protocol.
* **Contextual Draft Generation:** Automatically synthesizes complex or urgent emails into executive summaries and formats polite, professional response drafts.
* **State-Tracked Telegram Interface:** Uses an asynchronous update tracking design to intercept human feedback via a Telegram bot without cross-contaminating queue cycles or processing duplicate instructions.
* **Natural Language Interpretation:** Empowers the user to type conversational commands rather than rigid buttons; a secondary AI classification engine evaluates the user's explicit intent.

---

## 🏗️ System Architecture


```

[ Gmail Inbox ] ──(Pulls Unread)──> [ Python Agent Core ]
│
(Forwards Data)
│
▼
[ OpenRouter LLM ]
│
(Priority Assessment)
│
▼
[ Telegram Bot App ] <──(Sends Alert)── [ Agent Engine ]
│
(User Text Response)
│
▼
[ Intent Classifier LLM ] ──(YES / NO)──> [ Gmail Modify Execution ]

```

---

## 🛠️ Installation & Setup

### 1. Prerequisites
Ensure you have Python 3.10+, `pip`, and a Linux/Unix-based development terminal (like Debian/Penguin on ChromeOS).

### 2. Clone and Environment Initialization
```bash
git clone [https://github.com/yourusername/email-executive-agent.git](https://github.com/yourusername/email-executive-agent.git)
cd email-executive-agent

# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install pyTelegramBotAPI openai google-auth-oauthlib google-auth-transport google-api-python-client

```

### 3. API Configuration

1. **Google Cloud Platform:** Create a project on the GCP Console, enable the **Gmail API**, configure your OAuth Consent Screen, and download your client credentials as `credentials.json` into the root directory.
2. **Telegram Bot:** Generate a webhook-ready token via `@BotFather` and fetch your numeric unique ID from `@userinfobot`.
3. **OpenRouter:** Sign up at OpenRouter.ai and generate a free-tier API key string.

### 4. Configuration Variables

Update the configuration block directly inside `agent.py`:

```python
TELEGRAM_TOKEN = "YOUR_TELEGRAM_BOT_TOKEN"
TELEGRAM_CHAT_ID = "YOUR_PERSONAL_CHAT_ID"
OPENAI_API_KEY = "YOUR_OPENROUTER_API_KEY"

```

---

## 💻 Usage

To launch the background processing engine, run:

```bash
python agent.py

```

### Script Lifecycle:

1. On the first initialization, a secure local browser window opens requesting Google Authentication authorization.
2. Upon approval, an encrypted access key is compiled into a local cache asset (`token.json`) for silent authentication on subsequent initializations.
3. The agent begins polling. If an email is flagged as priority, it will dispatch an interactive briefing directly to your mobile Telegram app.
4. Reply to the Telegram text message to approve (`YES`), skip (`NO`), or pass an overarching instruction to the dynamic engine.

---

## 🛡️ Exception Handling & Stability

* **NoneType Response Shielding:** The pipeline features automated type-checking to capture empty payloads or connection timeouts safely from open-source API endpoints, mapping unstable responses to an automated fallback queue instead of causing software crashes.
* **History Synchronization:** The execution engine offsets `update_id` indices on every iteration, guaranteeing that the pipeline isolates old notifications and acts exclusively on new real-time stream data.

```

```

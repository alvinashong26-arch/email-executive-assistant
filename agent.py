import os
import time
import base64
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
import telebot
from openai import OpenAI

# ==================== CONFIGURATION ====================
SCOPES = ['https://www.googleapis.com/auth/gmail.modify']

TELEGRAM_TOKEN = "8750675371:AAE_VT3zQ5ZUDOuWhk0MXw65p8CDkcXcx6M"
TELEGRAM_CHAT_ID = "2121493130"
OPENAI_API_KEY = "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"

bot = telebot.TeleBot(TELEGRAM_TOKEN)
ai_client = OpenAI(
    api_key=OPENAI_API_KEY,
    base_url="https://openrouter.ai/api/v1"
)
# =======================================================

def get_gmail_service():
    """Handles the secure OAuth authentication with Gmail."""
    creds = None
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                'credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        with open('token.json', 'w') as token:
            token.write(creds.to_json())

    return build('gmail', 'v1', credentials=creds)

def parse_email(msg):
    """Extracts the sender, subject, and snippet from raw email data."""
    payload = msg.get('payload', {})
    headers = payload.get('headers', [])
    
    subject = "No Subject"
    sender = "Unknown"
    for header in headers:
        if header['name'].lower() == 'subject':
            subject = header['value']
        if header['name'].lower() == 'from':
            sender = header['value']

    snippet = msg.get('snippet', '')
    return sender, subject, snippet

def get_latest_interaction(last_update_id):
    """Fetches only NEW updates from Telegram to avoid double-processing."""
    try:
        updates = bot.get_updates(offset=last_update_id + 1, timeout=1)
        if updates:
            return updates[-1].message, updates[-1].update_id
    except Exception:
        pass
    return None, last_update_id

def process_inbox():
    try:
        service = get_gmail_service()
        results = service.users().messages().list(userId='me', q='is:unread label:INBOX').execute()
        messages = results.get('messages', [])

        if not messages:
            print("No new unread emails.")
            return

        # Initialize the offset tracker with current updates so we skip old history
        init_updates = bot.get_updates(offset=-1)
        last_update_id = init_updates[-1].update_id if init_updates else 0

        for msg_meta in messages:
            msg_id = msg_meta['id']
            msg = service.users().messages().get(userId='me', id=msg_id, format='full').execute()
            sender, subject, snippet = parse_email(msg)

            print(f"Processing email from {sender}: {subject}")

            prompt = f"From: {sender}\nSubject: {subject}\nSnippet: {snippet}\n\n" \
                     f"Analyze if this email is urgent or highly relevant. If it is, provide a brief summary and " \
                     f"draft a professional, polite response. If it is junk or irrelevant, reply with the exact word: IGNORE"

            response = ai_client.chat.completions.create(
                model="openrouter/free",
                messages=[
                    {"role": "system", "content": "You are an executive assistant agent evaluating emails."},
                    {"role": "user", "content": prompt}
                ]
            )

            # Safe validation for empty or weird AI responses to prevent NoneType crashes
            choice_message = response.choices[0].message if response.choices else None
            if choice_message and choice_message.content:
                analysis = choice_message.content.strip()
            else:
                print("⚠️ OpenRouter returned an empty response or hit a block. Defaulting to IGNORE.")
                analysis = "IGNORE"

            if "IGNORE" in analysis.upper():
                print("AI evaluated this email as low-priority. Skipping...")
                service.users().messages().batchModify(
                    userId='me', 
                    body={'ids': [msg_id], 'removeLabelIds': ['UNREAD']}
                ).execute()
                continue

            alert_text = f"🚨 *New Priority Email Alert!*\n\n" \
                         f"*From:* {sender}\n" \
                         f"*Subject:* {subject}\n\n" \
                         f"*AI Analysis & Draft Finalization*:\n{analysis}\n\n" \
                         f"Reply to this alert with your instructions (e.g., 'Yes', 'No', or natural rules)."

            bot.send_message(TELEGRAM_CHAT_ID, alert_text, parse_mode="Markdown")

            # Smart Human Oversight Wait Loop
            approved = False
            start_wait = time.time()
            print("Waiting for fresh human instruction via Telegram...")
            
            while time.time() - start_wait < 120:  # 2 minute window per priority email
                incoming_msg, last_update_id = get_latest_interaction(last_update_id)
                
                if incoming_msg and incoming_msg.chat.id == int(TELEGRAM_CHAT_ID):
                    user_instruction = incoming_msg.text.strip()
                    print(f"User sent instruction: '{user_instruction}'")
                    
                    # Ask OpenRouter to evaluate your natural language instruction
                    eval_prompt = (
                        f"The user received a notification for an email from '{sender}' regarding '{subject}'.\n"
                        f"The user sent this instruction to their bot: '{user_instruction}'\n\n"
                        f"Based on this instruction, should this specific email reply be approved and sent?\n"
                        f"Respond with exactly one word: YES or NO."
                    )
                    
                    eval_res = ai_client.chat.completions.create(
                        model="openrouter/free",
                        messages=[
                            {"role": "system", "content": "You are a logical triage engine. Output ONLY 'YES' or 'NO'."},
                            {"role": "user", "content": eval_prompt}
                        ]
                    )
                    
                    eval_choice = eval_res.choices[0].message if eval_res.choices else None
                    if eval_choice and eval_choice.content:
                        decision = eval_choice.content.strip().upper()
                    else:
                        decision = "NO"
                    
                    if "YES" in decision:
                        approved = True
                        bot.send_message(TELEGRAM_CHAT_ID, f"✅ Instruction evaluated as APPROVAL for: {subject}")
                        break
                    else:
                        bot.send_message(TELEGRAM_CHAT_ID, f"❌ Instruction evaluated as SKIP/REJECT for: {subject}")
                        break
                        
                time.sleep(2)

            # Mark processed regardless of approval to clear the queue cleanly
            service.users().messages().batchModify(
                userId='me', 
                body={'ids': [msg_id], 'removeLabelIds': ['UNREAD']}
            ).execute()

    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == '__main__':
    print("Agent active... Checking inbox.")
    process_inbox()

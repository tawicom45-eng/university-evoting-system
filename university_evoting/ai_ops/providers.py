import os, collections, json, time
from django.utils import timezone

BLOCKED_TOPICS = ('hack', 'bypass', 'exploit', 'tamper', 'crack', 'ddos')
HELP_INTENTS = {
    'registration': 'Use your portal link to register with a valid institutional ID.',
    'login': 'If login fails, reset password or request a new OTP.',
    'otp': 'OTP codes expire quickly—request a fresh one and check spam.',
    'eligibility': 'Eligibility follows your role/program and election rules.',
    'voting': 'One vote per position while the election window is open.',
    'password': 'Use the password reset page and choose a strong password.',
    'already voted': 'Tokens are single-use. If used, you cannot vote again.',
}


class BaseProvider:
    def generate_reply(self, portal, conversation_context, user_message): ...
    def triage_ticket(self, subject, description, portal): ...
    def analyze_security(self, log_batch): ...


class FallbackRuleBasedProvider(BaseProvider):
    def generate_reply(self, portal, conversation_context, user_message):
        msg = user_message.lower()
        if any(b in msg for b in BLOCKED_TOPICS):
            return "I cannot assist with security bypass requests."
        for k, v in HELP_INTENTS.items():
            if k in msg:
                return v
        return "I’m not fully sure. I can create a support ticket for you."

    def triage_ticket(self, subject, description, portal):
        text = f"{subject} {description}".lower()
        cat = 'other'
        pri = 'medium'
        if 'login' in text: cat = 'login'
        if 'otp' in text or 'code' in text: cat = 'otp'
        if 'eligibility' in text: cat = 'eligibility'
        if 'vote' in text: cat = 'voting'
        if 'bug' in text or 'error' in text: cat = 'bug'
        if 'urgent' in text or 'cannot vote' in text: pri = 'high'
        return {
            'category': cat,
            'priority': pri,
            'summary': subject[:200],
            'suggested_action': "Review details and respond to the user with next steps."
        }

    def analyze_security(self, log_batch):
        alerts = []
        ip_counts = collections.Counter([l.get('ip_address') for l in log_batch if l.get('action') == 'LOGIN_FAIL'])
        for ip, cnt in ip_counts.items():
            if ip and cnt > 10:
                alerts.append({'severity': 'high', 'title': 'Many failed logins from IP',
                               'description': f'{cnt} failures from {ip}',
                               'metadata': {'ip': ip, 'count': cnt}, 'detected_by': 'rule'})
        otp_counts = collections.Counter([l.get('user_id') for l in log_batch if l.get('action') == 'OTP_FAIL'])
        for uid, cnt in otp_counts.items():
            if uid and cnt > 5:
                alerts.append({'severity': 'medium', 'title': 'OTP failures for user',
                               'description': f'{cnt} OTP failures',
                               'metadata': {'user_id': uid, 'count': cnt}, 'detected_by': 'rule'})
        if sum(1 for l in log_batch if l.get('action') == 'LOGIN_FAIL') > 20:
            alerts.append({'severity': 'medium', 'title': 'System-wide login failures spike',
                           'description': 'More than 20 failures in window', 'metadata': {}, 'detected_by': 'rule'})
        return alerts


class OpenAIProvider(BaseProvider):
    def __init__(self):
        import openai
        self.client = openai.OpenAI(api_key=os.environ["OPENAI_API_KEY"])

    def generate_reply(self, portal, conversation_context, user_message):
        if any(b in user_message.lower() for b in BLOCKED_TOPICS):
            return "I cannot assist with that request."
        prompt = f"You are a safe support assistant for a university voting system. Portal: {portal}. Do not reference vote data. Be concise."
        ctx = "\n".join([f"{m['sender']}: {m['text']}" for m in conversation_context][-6:])
        msg = self.client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": prompt},
                {"role": "user", "content": ctx + "\nUser: " + user_message}
            ],
            max_tokens=120,
            temperature=0.2
        )
        return msg.choices[0].message.content.strip()

    def triage_ticket(self, subject, description, portal):
        prompt = f"Summarize and categorize support ticket for portal {portal}. Return JSON with category, priority, summary, suggested_action."
        content = subject + "\n" + description
        resp = self.client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "system", "content": prompt}, {"role": "user", "content": content}],
            max_tokens=120,
            temperature=0.1
        )
        try:
            data = json.loads(resp.choices[0].message.content)
        except Exception:
            data = {"category": "other", "priority": "medium", "summary": subject[:200], "suggested_action": "Review manually"}
        return data

    def analyze_security(self, log_batch):
        return FallbackRuleBasedProvider().analyze_security(log_batch)


def get_provider():
    if os.environ.get("OPENAI_API_KEY"):
        try:
            return OpenAIProvider()
        except Exception:
            pass
    return FallbackRuleBasedProvider()

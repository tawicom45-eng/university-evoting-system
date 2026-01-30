Twilio SMS Integration

This project now sends SMS notifications via Twilio when a `SecurityQuestionSubmission` is approved.

Configuration

Set the following environment variables (or put them in `settings.py`):

- `TWILIO_ACCOUNT_SID` – Your Twilio Account SID
- `TWILIO_AUTH_TOKEN` – Your Twilio Auth Token
- `TWILIO_FROM_NUMBER` – The Twilio phone number to send SMS from (E.164 format, e.g. +1234567890)

You can add them to your environment or to a `.env` file used by your settings loader.

How it works

- When an admin marks a submission as `Approved`, a post-save signal (`accounts.signals.security_submission_post_save`) runs.
- The signal marks `profile.attributes['identity_verified']=True` and sends an approval email.
- If Twilio is configured, the signal will also attempt to send an SMS to the user's phone number stored in `profile.attributes['phone']` or `profile.attributes['mobile']`.
- If Twilio is not configured, the SMS text is logged for debugging.

Phone number normalization

The signal will normalize common Kenyan formats before sending:
- `0XXXXXXXXX` -> `+254XXXXXXXXX`
- `254XXXXXXXXX` -> `+254XXXXXXXXX`
- `+254XXXXXXXXX` stays as-is

If your user phone numbers are stored in another attribute path, update `accounts/signals.py` accordingly.

Testing

1. Set environment variables in your shell or `.env` file.
2. Rebuild your Docker image or install requirements:

```bash
pip install -r requirements.txt
```

3. Start the app and submit a security question entry as a test user.
4. Approve the submission in the Django admin and confirm the SMS is received.

Fallback

If Twilio fails or credentials are missing, the system logs the SMS payload instead of sending it.

Security

- Keep Twilio credentials secret. Do not check them into source control.
- Use environment secrets in your CI/CD pipelines and deployments.

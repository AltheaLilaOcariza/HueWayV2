import logging
import base64
import json
import os


from django.core.mail.backends.base import BaseEmailBackend
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

logger = logging.getLogger(__name__)

class GmailAPIEmailBackend(BaseEmailBackend):

    def send_messages(self, email_messages):
        if not email_messages:
            return 0

        try:
            token_b64 = os.getenv("GMAIL_TOKEN_JSON_B64")
            
            logger.warning("Gmail backend invoked.")
            logger.warning("Gmail token environment variable present: %s", bool(token_b64))

            if token_b64:
                token_data = json.loads(
                    base64.b64decode(token_b64).decode("utf-8")
                )
                credentials = Credentials.from_authorized_user_info(
                    token_data,
                    ["https://www.googleapis.com/auth/gmail.send"]
                )
            else:
                credentials = Credentials.from_authorized_user_file(
                    "gmail_token.json",
                    ["https://www.googleapis.com/auth/gmail.send"]
                )

            service = build(
                "gmail",
                "v1",
                credentials=credentials
            )

            sent_count = 0

            for email_message in email_messages:
                message = email_message.message()

                raw_message = base64.urlsafe_b64encode(
                    message.as_bytes()
                ).decode("utf-8")

                service.users().messages().send(
                    userId="me",
                    body={"raw": raw_message}
                ).execute()

                logger.warning("Gmail API accepted an email message")

                sent_count += 1

            return sent_count

        except Exception:
            logger.exception("Gmail API email sending failed.")

            if self.fail_silently:
                return 0
            raise


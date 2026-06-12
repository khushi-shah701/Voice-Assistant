"""Multi-step email composition and SMTP delivery."""

from __future__ import annotations

import logging
import re
import smtplib
from email.mime.text import MIMEText
from typing import Literal

from voice_assistant.exceptions import CommandExecutionError
from voice_assistant.settings import EmailSettings
from voice_assistant.skills.base import CommandResult

logger = logging.getLogger(__name__)

EmailStep = Literal["recipient", "subject", "message"]
_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class EmailFlow:
    """Collect recipient, subject, and message, then send via SMTP."""

    def __init__(self, settings: EmailSettings | None = None) -> None:
        self._settings = settings or EmailSettings()
        self._step: EmailStep | None = None
        self._recipient = ""
        self._subject = ""

    @property
    def active(self) -> bool:
        return self._step is not None

    def start(self) -> CommandResult:
        """Begin the email flow by asking for the recipient."""
        if not self._settings.configured:
            return CommandResult(
                "Email is not configured. Please add your SMTP settings.",
                handled=False,
            )

        self._step = "recipient"
        self._recipient = ""
        self._subject = ""
        return CommandResult("Who should I send the email to?")

    def cancel(self) -> CommandResult:
        """Abort the current email flow."""
        self._reset()
        return CommandResult("Email cancelled.")

    def advance(self, text: str) -> CommandResult:
        """Process the next step in the email flow."""
        cleaned = text.strip()
        if not cleaned:
            return CommandResult(
                "Sorry, I didn't catch that. Please try again.",
                handled=False,
            )

        if self._step == "recipient":
            return self._capture_recipient(cleaned)
        if self._step == "subject":
            return self._capture_subject(cleaned)
        if self._step == "message":
            return self._capture_message(cleaned)

        self._reset()
        return CommandResult(
            "Sorry, I couldn't continue the email. Let's start again.",
            handled=False,
        )

    def _capture_recipient(self, value: str) -> CommandResult:
        if not _EMAIL_RE.match(value):
            return CommandResult(
                "That doesn't look like a valid email address. Who should I send it to?",
                handled=False,
            )

        self._recipient = value
        self._step = "subject"
        return CommandResult("What is the subject of the email?")

    def _capture_subject(self, value: str) -> CommandResult:
        self._subject = value
        self._step = "message"
        return CommandResult("What should the message say?")

    def _capture_message(self, value: str) -> CommandResult:
        recipient = self._recipient
        subject = self._subject
        try:
            self._send_email(recipient=recipient, subject=subject, body=value)
        except CommandExecutionError as exc:
            self._reset()
            return CommandResult(exc.user_message, handled=False)

        self._reset()
        return CommandResult(f"Email sent to {recipient}.")

    def _send_email(self, *, recipient: str, subject: str, body: str) -> None:
        message = MIMEText(body)
        message["Subject"] = subject
        message["From"] = self._settings.sender
        message["To"] = recipient

        try:
            with smtplib.SMTP(self._settings.smtp_host, self._settings.smtp_port) as server:
                if self._settings.use_tls:
                    server.starttls()
                server.login(self._settings.smtp_user, self._settings.smtp_password)
                server.sendmail(self._settings.sender, [recipient], message.as_string())
        except smtplib.SMTPException as exc:
            logger.error("SMTP send failed: %s", exc)
            raise CommandExecutionError(
                f"SMTP send failed: {exc}",
                user_message="I couldn't send the email. Please check your SMTP settings.",
            ) from exc
        except OSError as exc:
            logger.error("SMTP connection failed: %s", exc)
            raise CommandExecutionError(
                f"SMTP connection failed: {exc}",
                user_message="I couldn't connect to the email server.",
            ) from exc

        logger.info("Email sent to %s with subject %r", recipient, subject)

    def _reset(self) -> None:
        self._step = None
        self._recipient = ""
        self._subject = ""

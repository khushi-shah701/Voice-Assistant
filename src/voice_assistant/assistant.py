"""Voice assistant session orchestration."""

from __future__ import annotations

from email.mime import message
import logging
import traceback

from voice_assistant import console
from voice_assistant.audio import AudioSettings, create_recognizer, create_tts, tts
from voice_assistant.audio.base import SpeechRecognizer, TextToSpeech
from voice_assistant.exceptions import VoiceAssistantError
from voice_assistant.nlp import CommandProcessor

logger = logging.getLogger(__name__)

NO_INPUT_MESSAGE = "Sorry, I didn't catch that. Please try again."
GENERIC_ERROR_MESSAGE = "Something went wrong. Please try again."


class VoiceAssistant:
    """Coordinates listening, command processing, and spoken responses."""

    def __init__(
        self,
        settings: AudioSettings | None = None,
        processor: CommandProcessor | None = None,
    ) -> None:
        self._settings = settings or AudioSettings()
        self._processor = processor or CommandProcessor()

    def run(self) -> None:
        """Run the assistant until the user says exit, quit, stop, bye, or goodbye."""
        recognizer: SpeechRecognizer | None = None
        tts: TextToSpeech | None = None

        try:
            recognizer = create_recognizer(self._settings)
            tts = create_tts(self._settings)

            while True:
                if self._interact(recognizer, tts):
                    break
        except VoiceAssistantError as exc:
            self._handle_failure(exc.user_message, exc=exc, tts=tts)
        except Exception as exc:
            import traceback
            traceback.print_exc()
            raise
        finally:
            if recognizer is not None:
                recognizer.close()
            if tts is not None:
                tts.close()

    def _interact(self, recognizer: SpeechRecognizer, tts: TextToSpeech) -> bool:
        """Run one listen → process → speak turn.

        Returns True when the session should end.
        """
        console.show_listening()
        result = recognizer.listen(
            timeout=self._settings.listen_timeout,
            phrase_time_limit=self._settings.phrase_time_limit,
        )

        if result is None:
            self._respond(tts, NO_INPUT_MESSAGE)
            return False

        console.show_user(result.text)
        command = self._processor.process(result.text)
        self._respond(tts, command.response)
        return command.exit_session

    def _respond(self, tts: TextToSpeech, message: str) -> None:
        console.show_assistant(message)
        tts.speak(message)

    def _handle_failure(
        self,
        message: str,
        *,
        exc: Exception,
        tts: TextToSpeech | None,
    ) -> None:
        logger.error("Assistant error: %s", exc)
        console.show_error(message)
        if tts is None:
            return
        try:
            tts.speak(message)
        except VoiceAssistantError:
            logger.debug("Unable to speak error feedback", exc_info=True)

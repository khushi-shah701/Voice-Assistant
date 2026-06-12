from unittest.mock import patch

from voice_assistant.nlp import CommandProcessor, IntentDetector

detector = IntentDetector()
samples = [
    ("hey there", "GREETING"),
    ("good morning", "GREETING"),
    ("tell me what time it is", "TIME"),
    ("current time", "TIME"),
    ("what day is it today", "DATE"),
    ("today's date", "DATE"),
    ("look up python tutorials", "SEARCH"),
    ("google weather forecast", "SEARCH"),
    ("search for cats", "SEARCH"),
    ("random phrase", "UNKNOWN"),
]

for text, expected in samples:
    intent = detector.detect(text).intent.name
    assert intent == expected, f"{text!r} -> {intent} != {expected}"
    print(f"OK: {text!r} -> {intent}")

with patch("voice_assistant.skills.search.webbrowser.open", return_value=True):
    processor = CommandProcessor()
    for text in ["good evening", "do you know the time", "look up AI news"]:
        print(f"Response: {processor.process(text).response}")

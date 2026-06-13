# Voice Assistant

A Python-based Voice Assistant that listens to voice commands, processes user intent, and responds using speech synthesis. The assistant supports conversational interactions and can perform useful tasks such as greetings, time and date queries, web searches, weather updates, and session control.

---

## Features

### Speech Recognition

* Listens to user voice commands through the microphone.
* Converts speech to text using Google Speech Recognition.

### Text-to-Speech

* Converts assistant responses into spoken audio.
* Provides natural voice feedback for all supported commands.

### Natural Language Processing (NLP)
* Detects user intent from natural language commands.
* Extracts entities such as city names, search queries, and application names.
* Routes commands to appropriate skills automatically.

### Greeting Commands

Supported commands:

* Hello
* Hi
* Hey

Example:

* User: "Hello"
* Assistant: "Hello, how can I help you today?"

### Time Queries

Supported commands:

* What time is it?
* Tell me the time

Example:

* User: "What time is it?"
* Assistant: "The current time is 10:45 AM."

### Date Queries

Supported commands:

* What is today's date?
* Tell me the date

Example:

* User: "Tell me the date"
* Assistant: "Today's date is Monday, June 15, 2026."

### Web Search

Supported commands:

* Search Python tutorials
* Search machine learning

Example:

* User: "Search Python tutorials"
* Assistant: "Searching for Python tutorials"

The assistant automatically opens Google search results in the default web browser.

### Weather Information

Supported commands:

* What's the weather in Delhi?
* Weather in Mumbai
* Tell me the weather in London

Example:

* User: "What's the weather in Delhi?"
* Assistant: "The weather in Delhi is 42 degrees Celsius with clear sky."

Weather data is fetched using the OpenWeatherMap API.

### Open Applications

Supported commands:

* Open Chrome
* Open Notepad
* Open Calculator
* Open VS Code

Launches installed desktop applications directly from voice commands.

### Reminders

Supported commands:

* Remind me to submit the report at 5 PM
* Set a reminder for meeting at 3 PM

Features:

* Reminder scheduling
* Voice confirmation
* Local reminder storage

### Email Sending

Supported commands:

* Send an email to John
* Email the project report

Features:

* Compose emails using voice commands
* Send emails through SMTP integration
* Recipient and message handling

### Exit Commands

Supported commands:

* Exit
* Quit
* Stop
* Bye
* Goodbye

Example:

* User: "Goodbye"
* Assistant: "Goodbye. Have a great day!"

---

## Project Structure

```text
voice-assistant/
│
├── src/
│   └── voice_assistant/
│       ├── audio/
│       ├── nlp/
│       ├── skills/
│       ├── assistant.py
│       ├── settings.py
│       └── main.py
│
├── tests/
├── .env
├── requirements.txt
└── README.md
```

---

## Technologies Used

* Python 3.x
* SpeechRecognition
* PyAudio
* pyttsx3 / TTS Engine
* Requests
* OpenWeatherMap API
* Regular Expressions (Regex)
* Object-Oriented Programming

---

## Installation

### 1. Clone the Repository

```bash
git clone <repository-url>
cd voice-assistant
```

### 2. Create Virtual Environment

```bash
python -m venv .venv
```

### 3. Activate Virtual Environment

Windows:

```bash
.venv\Scripts\activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Environment Configuration

Create a `.env` file in the project root:

```env
OPENWEATHERMAP_API_KEY=your_api_key_here
VOICE_WEATHER_CITY=London
VOICE_WEATHER_UNITS=metric
```

Get a free API key from OpenWeatherMap.

---

## Running the Application

From the project root:

```bash
set PYTHONPATH=src
python -m voice_assistant.main
```

PowerShell:

```powershell
$env:PYTHONPATH="src"
python -m voice_assistant.main
```

---

## Sample Conversation

```text
🎙️ Listening...

You: Hello

Assistant: Hello, how can I help you today?

You: What time is it?

Assistant: The current time is 10:45 AM.

You: What's the weather in Delhi?

Assistant: The weather in Delhi is 42 degrees Celsius with clear sky.

You: Search Python tutorials

Assistant: Searching for Python tutorials.

You: Goodbye

Assistant: Goodbye. Have a great day!
```

---

## Future Enhancements

* AI chatbot integration (OpenAI/Gemini)
* WhatsApp messaging
* News updates
* Music playback
* Calendar integration
* Smart home automation
* Face recognition
* Multi-language support
* Offline speech recognition
---

## Author

Khushi Shah

Computer Engineering Student


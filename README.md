# 🎙️ AI Voice-Activated Personal Assistant

An AI-powered **Voice-Activated Personal Assistant** built with **FastAPI**, **MongoDB**, **Speech Recognition**, and **External APIs**. The assistant understands voice commands, performs tasks like setting reminders, checking weather, and reading news, and responds through text-to-speech.

> **QSkill Internship Project** — Demonstrates Python backend development, API design, database integration, and speech processing.

---

## ✨ Features

| Feature | Description |
|---|---|
| 🎤 **Voice Commands** | Accept voice input via microphone, detect intent, and execute actions |
| 🌤️ **Weather Updates** | Real-time weather data from OpenWeatherMap for any city |
| 📰 **News Reader** | Top 5 headlines from NewsAPI with category filtering |
| 📌 **Reminder Manager** | Create, view, and delete reminders stored in MongoDB |
| 🔊 **Text-to-Speech** | All responses are spoken aloud using pyttsx3 |
| 💬 **Conversation History** | Every interaction is logged to MongoDB for review |
| 🖥️ **Web Dashboard** | Beautiful dark-theme HTML dashboard with glassmorphism design |
| 📝 **REST APIs** | Full CRUD API with Swagger documentation |

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| **Backend** | Python 3.12+, FastAPI, Uvicorn, Pydantic |
| **Database** | MongoDB, PyMongo |
| **Speech** | SpeechRecognition, pyttsx3, faster-whisper (optional) |
| **APIs** | OpenWeatherMap API, NewsAPI |
| **Testing** | Pytest, Postman |
| **Frontend** | HTML5, CSS3, Vanilla JavaScript |

---

## 📁 Project Structure

```
voice_assistant/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI app configuration
│   ├── config.py               # Environment settings (pydantic-settings)
│   ├── database.py             # MongoDB connection manager
│   ├── models.py               # Pydantic request/response models
│   ├── routes/
│   │   ├── assistant.py        # Voice command & history endpoints
│   │   ├── reminders.py        # Reminder CRUD endpoints
│   │   ├── weather.py          # Weather endpoint
│   │   └── news.py             # News endpoint
│   └── services/
│       ├── intent_service.py   # Command intent detection
│       ├── reminder_service.py # Reminder MongoDB operations
│       ├── conversation_service.py # Conversation history ops
│       ├── weather_service.py  # OpenWeatherMap API client
│       ├── news_service.py     # NewsAPI client
│       ├── speech_service.py   # Microphone → text
│       └── tts_service.py      # Text → speech
├── static/
│   ├── index.html              # Dashboard HTML
│   ├── style.css               # Dashboard styles
│   └── script.js               # Dashboard JavaScript
├── tests/
│   ├── test_assistant.py       # Intent detection & command tests
│   ├── test_reminders.py       # Reminder CRUD tests
│   ├── test_weather.py         # Weather endpoint tests
│   └── test_news.py            # News endpoint tests
├── postman/
│   └── VoiceAssistant.postman_collection.json
├── requirements.txt
├── .env.example
├── .gitignore
├── run.py                      # Entry point
└── README.md
```

---

## 🚀 Getting Started

### Prerequisites

- **Python 3.12+** — [Download](https://www.python.org/downloads/)
- **MongoDB** — [Install](https://www.mongodb.com/try/download/community) or use [MongoDB Atlas](https://www.mongodb.com/cloud/atlas) (free tier)
- **Git** — [Download](https://git-scm.com/downloads)
- **Postman** — [Download](https://www.postman.com/downloads/) (for API testing)

### Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/your-username/voice-assistant.git
   cd voice-assistant
   ```

2. **Create a virtual environment:**
   ```bash
   python -m venv venv

   # Windows
   venv\Scripts\activate

   # macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables:**
   ```bash
   # Copy the example file
   cp .env.example .env

   # Edit .env with your API keys
   # Get OpenWeatherMap key: https://openweathermap.org/api
   # Get NewsAPI key: https://newsapi.org/
   ```

5. **Start MongoDB:**
   ```bash
   # If using local MongoDB
   mongod

   # Or update MONGODB_URI in .env for Atlas
   ```

6. **Run the application:**
   ```bash
   python run.py
   ```

7. **Open in browser:**
   - **Dashboard:** http://localhost:8000
   - **API Docs (Swagger):** http://localhost:8000/docs
   - **API Docs (ReDoc):** http://localhost:8000/redoc

---

## 📡 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/voice-command` | Process a text command |
| `POST` | `/voice-listen` | Listen via microphone and process |
| `GET` | `/history` | Get conversation history |
| `POST` | `/reminders` | Create a new reminder |
| `GET` | `/reminders` | List all reminders |
| `GET` | `/reminders/{id}` | Get a specific reminder |
| `DELETE` | `/reminders/{id}` | Delete a reminder |
| `GET` | `/weather/{city}` | Get weather for a city |
| `GET` | `/news` | Get top news headlines |
| `GET` | `/health` | Health check |

### Example Request — Voice Command

```bash
curl -X POST http://localhost:8000/voice-command \
  -H "Content-Type: application/json" \
  -d '{"command": "What is the weather in Mumbai?"}'
```

### Example Response

```json
{
  "intent": "weather",
  "response_text": "The current temperature in Mumbai is 32.5°C with scattered clouds...",
  "data": {
    "city": "Mumbai",
    "temperature": 32.5,
    "humidity": 65,
    "wind_speed": 4.2,
    "description": "Scattered Clouds"
  },
  "spoken": true
}
```

---

## 🎤 Voice Commands

| Command | Intent |
|---|---|
| "What's the weather in Mumbai?" | Weather lookup |
| "Temperature in Delhi" | Weather lookup |
| "Read the latest news" | News headlines |
| "Technology news" | News (filtered) |
| "Set a reminder to submit project tomorrow at 10 AM" | Create reminder |
| "Show my reminders" | List reminders |
| "Delete reminder about meeting" | Delete reminder |
| "What time is it?" | Current time |
| "What's today's date?" | Current date |
| "Hello!" | Greeting |
| "Help" | Show capabilities |

---

## 🧪 Testing

### Run Tests

```bash
# Run all tests
pytest tests/ -v

# Run specific test file
pytest tests/test_assistant.py -v

# Run with output
pytest tests/ -v -s
```

### Postman Testing

1. Open Postman
2. Click **Import** → Select `postman/VoiceAssistant.postman_collection.json`
3. Set the `base_url` variable to `http://localhost:8000`
4. Run requests in each folder to test all endpoints

---

## 🔧 Configuration

All configuration is managed via the `.env` file:

| Variable | Description | Default |
|---|---|---|
| `MONGODB_URI` | MongoDB connection string | `mongodb://localhost:27017` |
| `DB_NAME` | Database name | `voice_assistant` |
| `OPENWEATHER_API_KEY` | OpenWeatherMap API key | *(required)* |
| `NEWS_API_KEY` | NewsAPI key | *(required)* |
| `WHISPER_ENABLED` | Use offline Whisper model | `false` |
| `WHISPER_MODEL` | Whisper model size | `tiny` |
| `HOST` | Server host | `0.0.0.0` |
| `PORT` | Server port | `8000` |

---

## 📦 MongoDB Collections

### `reminders`
```json
{
  "_id": "ObjectId",
  "title": "Submit internship project",
  "date": "2026-07-01",
  "time": "10:00",
  "status": "active",
  "created_at": "2026-06-16T10:00:00"
}
```

### `conversations`
```json
{
  "_id": "ObjectId",
  "user_command": "What's the weather in Mumbai?",
  "response": "Temperature is 32°C...",
  "intent": "weather",
  "timestamp": "2026-06-16T10:00:00"
}
```

---

## 🌿 Git Workflow

```bash
# Initialize repository
git init
git add .
git commit -m "Initial commit: Voice Assistant project"

# Create and push to GitHub
git remote add origin https://github.com/your-username/voice-assistant.git
git branch -M main
git push -u origin main

# Feature branch workflow
git checkout -b feature/add-wake-word
# ... make changes ...
git add .
git commit -m "feat: add wake word support"
git push origin feature/add-wake-word
# Create Pull Request on GitHub
```

### Commit Convention

- `feat:` — New feature
- `fix:` — Bug fix
- `docs:` — Documentation changes
- `style:` — Code formatting
- `refactor:` — Code refactoring
- `test:` — Adding tests
- `chore:` — Maintenance tasks

---

## 📄 License

This project is created for educational purposes as part of the QSkill Internship program.

---

## 👤 Author

Built with ❤️ as a backend development portfolio project.

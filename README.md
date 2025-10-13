# AI Agent Platform

A full-stack platform for creating and interacting with AI agents via text and voice. Built with Django REST Framework and React.

## Features

- **Agent Management**: Create, update, and manage AI agents with custom prompts
- **Chat Sessions**: Multiple conversation sessions per agent with message history
- **Text Messaging**: Send messages and receive AI-generated responses via OpenAI
- **Voice Interaction**: Async voice messaging with Speech-to-Text and Text-to-Speech
- **Interactive API Docs**: Swagger/OpenAPI documentation with live testing
- **Comprehensive Tests**: Full test suite with pytest and coverage reporting
- **Docker Ready**: Containerized deployment with docker-compose

## Tech Stack

**Backend**: Django 4.2, Django REST Framework, OpenAI API, SQLite, pytest  
**Frontend**: React 18, Vite, Ant Design, Axios  
**Deployment**: Docker, Gunicorn, Nginx

---

## Quick Start

### Prerequisites
- Python 3.10+
- Node.js 18+
- Docker & Docker Compose
- OpenAI API key

### Setup with Docker (Recommended)

1. **Clone and navigate to project**:
   ```bash
   cd "Revealsite Assessment"
   ```

2. **Create `.env` file** in project root:
   ```env
   OPENAI_API_KEY=your-openai-api-key-here
   DEBUG=True
   SECRET_KEY=your-secret-key
   ALLOWED_HOSTS=localhost,127.0.0.1
   ```

3. **Start services**:
   ```bash
   docker-compose up --build -d
   ```

4. **Access application**:
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/api/docs/

### Local Development Setup

**Backend**:
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Create .env file with OPENAI_API_KEY
python manage.py migrate
python manage.py runserver
```

**Frontend**:
```bash
cd frontend
npm install
npm run dev
```

---

## Configuration

### Environment Variables

Create `.env` file in project root:

```env
# Required
OPENAI_API_KEY=sk-your-key-here

# Optional (with defaults)
DEBUG=True
SECRET_KEY=your-secret-key
ALLOWED_HOSTS=localhost,127.0.0.1
```

Get your OpenAI API key: https://platform.openai.com/api-keys

---

## Usage

### 1. Create an Agent

**Via UI**:
1. Open http://localhost:3000
2. Click "New Agent"
3. Enter name: "Customer Support Agent"
4. Enter prompt: "You are a helpful customer support assistant"
5. Click "Create"

**Via API**:
```bash
curl -X POST http://localhost:8000/api/agents/ \
  -H "Content-Type: application/json" \
  -d '{"name":"Support Agent","prompt":"You are helpful"}'
```

### 2. Start a Chat Session

- Click on an agent
- Click "New Chat"
- Start messaging!

### 3. Send Text Messages

- Type your message in the chat input
- Press Enter or click Send
- Receive AI response

### 4. Send Voice Messages

- Click the microphone button 🎤
- Speak your message
- Click microphone again to stop
- Wait for transcription and AI voice response
- Audio plays automatically

### 5. Play Audio for Any Response

- Click the speaker icon 🔊 next to any assistant message
- Audio generates on first click (then cached)
- Click pause icon ⏸️ to stop playback

---

## API Documentation

### Interactive Documentation

**Swagger UI**: http://localhost:8000/api/docs/  
- Test all endpoints directly in browser
- See request/response examples
- Execute live API calls

**ReDoc**: http://localhost:8000/api/redoc/  
**OpenAPI Schema**: http://localhost:8000/api/schema/

### Key Endpoints

**Agents**:
- `GET /api/agents/` - List agents
- `POST /api/agents/` - Create agent
- `PUT /api/agents/{id}/` - Update agent
- `DELETE /api/agents/{id}/` - Delete agent

**Sessions**:
- `GET /api/sessions/` - List sessions
- `POST /api/sessions/` - Create session
- `GET /api/sessions/{id}/` - Get session with messages
- `POST /api/sessions/{id}/send_message/` - Send text message
- `POST /api/sessions/{id}/send_voice_message/` - Send voice message

**Messages**:
- `GET /api/messages/` - List messages
- `POST /api/messages/{id}/generate_audio/` - Generate TTS audio

### Postman Collection

Import `postman_collection.json` into Postman for ready-to-use API tests.

---

## Testing

### Run Tests

```bash
# Using Docker
docker-compose exec backend pytest agents/tests/ -v

# With coverage
docker-compose exec backend pytest agents/tests/ --cov=agents --cov-report=html

# View HTML report
docker cp ai-agent-backend:/app/htmlcov ./backend/htmlcov
open backend/htmlcov/index.html
```

### Test Results
- **27 tests** covering models and API endpoints
- **76% code coverage**
- **100% coverage** on database models
- Execution time: ~4 seconds

---

## Project Structure

```
├── backend/
│   ├── ai_platform/          # Django settings
│   ├── agents/              # Main app
│   │   ├── models.py         # Agent, ChatSession, Message
│   │   ├── views.py          # REST API endpoints
│   │   ├── serializers.py    # DRF serializers
│   │   ├── services/         # OpenAI & Voice services
│   │   └── tests/            # pytest test suite
│   ├── requirements.txt
│   └── Dockerfile
│
├── frontend/
│   ├── src/
│   │   ├── pages/
│   │   │   ├── HomePage/     # Agent management
│   │   │   └── ChatPage/     # Chat with voice
│   │   └── services/api.js   # API client
│   ├── package.json
│   └── Dockerfile
│
├── docker-compose.yml        # Container orchestration
├── postman_collection.json   # API testing
└── README.md                # This file
```

---

## Voice Interaction Flow

1. User clicks microphone → records audio → clicks to stop
2. Frontend sends audio file to backend
3. Backend transcribes with **OpenAI Whisper** (Speech-to-Text)
4. Backend gets AI response via **OpenAI GPT**
5. Backend converts response to speech with **OpenAI TTS**
6. Backend returns audio URL
7. Frontend plays audio response

This is an **asynchronous request/response** model (not real-time streaming).

---

## Deployment

### Docker (Recommended)

```bash
# Start all services
docker-compose up -d --build

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Production Considerations

1. Set `DEBUG=False` in `.env`
2. Use strong `SECRET_KEY`
3. Configure proper `ALLOWED_HOSTS`
4. Use PostgreSQL instead of SQLite
5. Set up HTTPS
6. Configure specific CORS origins

---

## Troubleshooting

### "OpenAI API key not configured"
→ Add `OPENAI_API_KEY` to `.env` file and restart containers

### "No such table: agents_agent"
→ Run migrations:
```bash
docker-compose exec backend python manage.py migrate
```

### Voice recording not working
→ Grant microphone permissions and use Chrome/Edge browser

### Port already in use
→ Stop existing services or change ports in docker-compose.yml

---

## API Examples

### Create Agent & Session
```bash
# Create agent
AGENT_ID=$(curl -s -X POST http://localhost:8000/api/agents/ \
  -H "Content-Type: application/json" \
  -d '{"name":"Helper","prompt":"You are helpful"}' \
  | jq -r '.id')

# Create session
SESSION_ID=$(curl -s -X POST http://localhost:8000/api/sessions/ \
  -H "Content-Type: application/json" \
  -d "{\"agent\":\"$AGENT_ID\"}" \
  | jq -r '.id')

# Send message
curl -X POST http://localhost:8000/api/sessions/$SESSION_ID/send_message/ \
  -H "Content-Type: application/json" \
  -d '{"message":"Hello!"}'
```

---

## Database Models

**Agent**: AI agent with name and system prompt  
**ChatSession**: Conversation session linked to an agent  
**Message**: Individual message in a session (user/assistant/system)

All models use UUIDs as primary keys and include timestamps.

### Database Migrations

**Migration Scripts**: `backend/agents/migrations/0001_initial.py`

**Run Migrations**:
```bash
# Using Docker
docker-compose exec backend python manage.py migrate

# Locally
cd backend && python manage.py migrate
```

**Check Migration Status**:
```bash
docker-compose exec backend python manage.py showmigrations
```

---

## Development

### Run Tests
```bash
cd backend
pytest agents/tests/ -v --cov=agents
```

### Check API Documentation
```bash
open http://localhost:8000/api/docs/
```

### Build for Production
```bash
# Frontend
cd frontend && npm run build

# Backend
cd backend
gunicorn ai_platform.wsgi:application --bind 0.0.0.0:8000
```

---

## License

MIT License

---

## Support

- **API Documentation**: http://localhost:8000/api/docs/
- **Postman Collection**: `postman_collection.json`
- **Test Suite**: `backend/agents/tests/`

For issues, check the Swagger API docs first, then review backend logs:
```bash
docker-compose logs backend --tail 50
```

---

---

## 📦 Assessment Deliverables

All required deliverables are included. See `DELIVERABLES.md` for detailed mapping:

Backend source code (`/backend/`)  
Database models (`backend/agents/models.py`)  
Migration scripts (`backend/agents/migrations/0001_initial.py`)  
API documentation (http://localhost:8000/api/docs/)  
Postman collection (`postman_collection.json`)  
Test suite with instructions (`backend/agents/tests/` + this README)  
Dockerfiles (`backend/Dockerfile`, `frontend/Dockerfile`)  
requirements.txt (`backend/requirements.txt`)  
README.md with setup and usage (this file)  
Frontend web pages (`frontend/src/pages/`)  

---

**Built with Django, React, and OpenAI**

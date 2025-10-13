# Backend - AI Agent Platform

Django REST Framework backend for the AI Agent Platform.

## Setup

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
echo "OPENAI_API_KEY=your-key-here" > .env

# Run migrations
python manage.py migrate

# Start server
python manage.py runserver
```

Access at http://localhost:8000

## API Documentation

- **Swagger UI**: http://localhost:8000/api/docs/
- **ReDoc**: http://localhost:8000/api/redoc/

## Testing

```bash
# Run tests
pytest agents/tests/ -v

# With coverage
pytest agents/tests/ --cov=agents --cov-report=html

# View coverage
open htmlcov/index.html
```

## Database Models

- **Agent**: AI agent with name and system prompt
- **ChatSession**: Conversation session for an agent
- **Message**: Individual message (user/assistant)

## Services

- **OpenAIService**: Chat completions via OpenAI API
- **VoiceService**: Speech-to-Text and Text-to-Speech

## Docker

```bash
docker build -t ai-agent-backend .
docker run -p 8000:8000 -e OPENAI_API_KEY=your-key ai-agent-backend
```

# Frontend - AI Agent Platform

React frontend for the AI Agent Platform with voice support.

## Setup

```bash
# Install dependencies
npm install

# Start development server
npm run dev
```

Access at http://localhost:3000

## Build

```bash
# Production build
npm run build

# Preview build
npm run preview
```

## Features

- Agent management (create, edit, delete)
- Chat interface with markdown support
- Voice recording (push-to-talk)
- Audio playback for AI responses
- On-demand TTS generation
- Responsive design

## Configuration

Create `.env` file:
```env
VITE_API_URL=http://localhost:8000/api
```

## Docker

```bash
docker build -t ai-agent-frontend .
docker run -p 3000:80 ai-agent-frontend
```

## Browser Support

- Chrome/Edge (recommended for voice features)
- Firefox
- Safari (limited voice support)

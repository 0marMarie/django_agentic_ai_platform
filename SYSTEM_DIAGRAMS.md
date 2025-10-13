# System Design Diagrams - AI Agent Platform

## 1. Text Message Sequence Diagram

![Text Message Sequence](./Images/Diagrams/Text%20Message%20Sequence%20Diagram.png)

**Shows**: The complete flow of sending a text message to an AI agent and receiving a response.

**Flow**:
1. User types message and clicks send
2. Frontend sends request to backend
3. Backend saves user message to database
4. Backend retrieves conversation history
5. Backend calls OpenAI GPT with context
6. Backend saves AI response
7. Frontend displays the conversation

---

## 2. Voice Message Sequence Diagram

![Voice Message Sequence](./Images/Diagrams/Voice%20Message%20Sequence%20Diagram.png)

**Shows**: The asynchronous voice interaction flow (push-to-talk model).

**Flow**:
1. User clicks microphone and speaks
2. User clicks again to stop recording
3. Frontend uploads audio file to backend
4. Backend transcribes with OpenAI Whisper (STT)
5. Backend saves user message with transcription
6. Backend gets AI response via OpenAI GPT
7. Backend converts response to speech via OpenAI TTS
8. Backend saves assistant message with audio
9. Frontend receives audio URL and plays response

**This demonstrates the async request/response model (not real-time streaming).**

---

## 3. Component Architecture Diagram

![Component Architecture](./Images/Diagrams/Component%20Architecture%20Diagram.png)

**Shows**: How the system components are organized and communicate.

**Layers**:
- **Frontend**: HomePage (Agent Management) + ChatPage (Chat Interface)
- **API Layer**: REST API client using Axios
- **Backend**: ViewSets for Agent, Session, and Message resources
- **Services**: OpenAI Service (chat) + Voice Service (STT/TTS)
- **Data Layer**: Models (Agent, Session, Message) + SQLite Database

---

## 4. Data Model Diagram (ERD)

![Data Model](./Images/Diagrams/Data%20Model%20erd.png)

**Shows**: Database schema and relationships.

**Entities**:
- **Agent**: Has many ChatSessions
- **ChatSession**: Belongs to Agent, has many Messages
- **Message**: Belongs to ChatSession

**All use UUIDs as primary keys for better scalability and security.**

---
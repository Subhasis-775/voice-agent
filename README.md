# Multi-Language AI Service Agent

A voice-first, agentic AI system helping users identify and apply for Indian welfare schemes in **Tamil (தமிழ்)** and **Hindi (हिंदी)**.

## Features
- **Voice-First**: Complete audio-in, audio-out interaction
- **Multi-Language**: Tamil & Hindi end-to-end support (STT → LLM → TTS)
- **Agentic Workflow**: LangGraph state machine with Planner-Executor-Evaluator pattern
- **Three Tools**: Scheme Search, Eligibility Checker, Profile Manager
- **Conversation Memory**: Maintains context across turns
- **Free Tier**: Uses Groq API (STT + LLM) + Browser TTS

## Setup Instructions

### Prerequisites
- Python 3.10+
- Node.js 18+
- Groq API Key (free at https://console.groq.com)

### Environment Variables
Create `.env` file in `backend` directory:
```env
GROQ_API_KEY=gsk_...
OPENAI_API_KEY=sk_...  # Optional, for TTS fallback
```

### Backend Setup
1. `cd backend`
2. Create `.env` file with GROQ_API_KEY
3. `.\venv\Scripts\activate` (Windows) or `source venv/bin/activate` (Mac/Linux)
4. `pip install -r requirements.txt`
5. `python -m uvicorn main:app --reload`

### Frontend Setup
1. `cd frontend`
2. `npm install`
3. `npm run dev`
4. Open http://localhost:5173

## Usage
1. Select language (Tamil or Hindi)
2. Click microphone button
3. Speak your query about government schemes
4. System responds with voice output

## Evaluation
See `TRANSCRIPT.md` for Tamil & Hindi interaction examples.

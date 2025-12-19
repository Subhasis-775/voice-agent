# Architecture: Multi-Language AI Service Agent

This document explains the lifecycle, decision flow, and memory of the Voice-Based Native Language Service Agent operating in **Tamil (தமிழ்)** and **Hindi (हिंदी)**.

## System Overview

The system follows a voice-first pipeline:
1. **Audio Input**: User speaks in Tamil or Hindi
2. **STT (Speech-to-Text)**: Groq Whisper-large-v3 transcribes audio with language-specific tuning (`ta` for Tamil, `hi` for Hindi)
3. **Agentic Core**: 
    - **Planner**: Groq Llama 3.3 analyzes the transcript and plans the next step in selected language
    - **Executor**: Agent calls tools (`search_schemes`, `check_eligibility`, `update_user_profile`) when needed
    - **Evaluator**: Agent reviews tool outputs and decides if more information is needed
4. **TTS (Text-to-Speech)**: Browser Web Speech API with native voices (`ta-IN`, `hi-IN`) converts responses to audio

## Agent Lifecycle (LangGraph State Machine)

```mermaid
graph TD
    A[User Voice Input] --> B[Groq Whisper STT]
    B --> C[LangGraph Agent Node]
    C --> D{Needs Tools?}
    D -->|Yes| E[Execute Tools]
    E --> C
    D -->|No| F[Generate Response]
    C --> F
    F --> G[Browser TTS]
    G --> H[Voice Output]
```

## Three-Tool Architecture
1. **search_schemes**: Searches government schemes across Tamil/Hindi/English fields
2. **check_eligibility**: Validates user eligibility with mock business logic
3. **update_user_profile**: Maintains user information across conversation turns

## Memory & Failure Handling
- **Memory**: Session-based `memory_store` persists conversation history and user profile (land ownership, income, etc.)
- **Failure Handling**: 
  - STT variations handled with flexible word-based search
  - Agent prompted to ask clarification in user'sselected language
  - Graceful error fallback returns tool results even on LangGraph limits

## Prompting Strategy
Dynamic system prompt enforces exclusive use of selected language (Tamil or Hindi). Agent acts as "Government Scheme Assistant" with explicit tool-calling instructions and failure recovery guidelines.

from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
import shutil
from typing import List, Optional
from openai import OpenAI
from agent import run_agent
from langchain_core.messages import HumanMessage, AIMessage
import uuid
from groq import Groq

app = FastAPI()
openai_client = OpenAI()  # For TTS only
groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory memory for demo (use Redis/MongoDB for production)
memory_store = {}

# Language code mapping (only Groq-supported languages)
LANGUAGE_CODE_MAP = {
    "Tamil (தமிழ்)": "ta",
    "Hindi (हिंदी)": "hi"
}

class ChatRequest(BaseModel):
    session_id: str
    message: str
    language: Optional[str] = "Tamil (தமிழ்)"

@app.post("/chat")
async def chat(request: ChatRequest):
    session_id = request.session_id
    if session_id not in memory_store:
        memory_store[session_id] = {"history": [], "user_info": {}, "language": request.language}
    
    # Update language if changed
    memory_store[session_id]["language"] = request.language
    
    state = memory_store[session_id]
    result = run_agent(request.message, state["history"], state["user_info"], request.language)
    
    # Update state
    memory_store[session_id]["history"] = result["messages"]
    memory_store[session_id]["user_info"] = result.get("user_info", {})
    
    last_msg = result["messages"][-1]
    return {"response": last_msg.content}

@app.post("/stt")
async def speech_to_text(file: UploadFile = File(...), language: str = Form("Tamil (தமிழ்)")):
    temp_file = f"temp_{uuid.uuid4()}.wav"
    with open(temp_file, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # Get language code
    lang_code = LANGUAGE_CODE_MAP.get(language, "ta")
    
    # Use Groq's Whisper API
    with open(temp_file, "rb") as audio_file:
        transcript = groq_client.audio.transcriptions.create(
            model="whisper-large-v3", 
            file=audio_file,
            language=lang_code,
            response_format="text"
        )
    
    os.remove(temp_file)
    return {"text": transcript}

@app.post("/tts")
async def text_to_speech(text: str = Form(...)):
    try:
        response = openai_client.audio.speech.create(
            model="tts-1",
            voice="alloy",
            input=text
        )
        
        temp_file = f"temp_out_{uuid.uuid4()}.mp3"
        response.stream_to_file(temp_file)
        
        from fastapi.responses import FileResponse
        return FileResponse(temp_file, media_type="audio/mpeg")
    except Exception as e:
        # If TTS fails (quota), return a silent mp3
        print(f"TTS Error: {e}")
        # Return a minimal empty response - frontend will handle gracefully
        from fastapi.responses import Response
        return Response(content=b"", media_type="audio/mpeg")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

import { useState, useRef, useEffect } from 'react';
import axios from 'axios';

const API_BASE = 'http://localhost:8000';

const LANGUAGES = {
  "Tamil (தமிழ்)": {
    ready: "பேசத் தயாராக உள்ளது",  
    recording: "பதிவு செய்கிறது...",
    processing: "செயல்படுகிறது...",
    error: "பிழை ஏற்பட்டது"
  },
  "Hindi (हिंदी)": {
    ready: "बोलने के लिए तैयार",
    recording: "रिकॉर्डिंग...",
    processing: "प्रोसेसिंग...",
    error: "त्रुटि हुई"
  }
};

function App() {
  const [selectedLanguage, setSelectedLanguage] = useState("Hindi (हिंदी)");
  const [messages, setMessages] = useState([]);
  const [isRecording, setIsRecording] = useState(false);
  const [isProcessing, setIsProcessing] = useState(false);
  const [status, setStatus] = useState(LANGUAGES["Hindi (हिंदी)"].ready);
  
  const mediaRecorderRef = useRef(null);
  const audioChunksRef = useRef([]);
  const sessionId = useRef(`session_${Date.now()}`);

  useEffect(() => {
    setStatus(LANGUAGES[selectedLanguage].ready);
  }, [selectedLanguage]);

  const startRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      mediaRecorderRef.current = new MediaRecorder(stream);
      audioChunksRef.current = [];

      mediaRecorderRef.current.ondataavailable = (e) => {
        audioChunksRef.current.push(e.data);
      };

      mediaRecorderRef.current.onstop = async () => {
        const audioBlob = new Blob(audioChunksRef.current, { type: 'audio/wav' });
        await handleAudioUpload(audioBlob);
        stream.getTracks().forEach(track => track.stop());
      };

      mediaRecorderRef.current.start();
      setIsRecording(true);
      setStatus(LANGUAGES[selectedLanguage].recording);
    } catch (err) {
      console.error("Mic error:", err);
      setStatus(LANGUAGES[selectedLanguage].error);
    }
  };

  const stopRecording = () => {
    if (mediaRecorderRef.current && isRecording) {
      mediaRecorderRef.current.stop();
      setIsRecording(false);
      setStatus(LANGUAGES[selectedLanguage].processing);
    }
  };

  const handleAudioUpload = async (blob) => {
    setIsProcessing(true);
    const formData = new FormData();
    formData.append('file', blob, 'user_audio.wav');
    formData.append('language', selectedLanguage);

    try {
      // 1. STT
      const sttRes = await axios.post(`${API_BASE}/stt`, formData);
      const userText = sttRes.data.text;
      
      setMessages(prev => [...prev, { role: 'user', content: userText }]);

      // 2. Chat Agent
      const chatRes = await axios.post(`${API_BASE}/chat`, {
        session_id: sessionId.current,
        message: userText,
        language: selectedLanguage
      });
      const aiText = chatRes.data.response;
      
      setMessages(prev => [...prev, { role: 'ai', content: aiText }]);

      // 3. TTS - Use browser's free Web Speech API
      if ('speechSynthesis' in window) {
        const utterance = new SpeechSynthesisUtterance(aiText);
        
        // Set language based on selection
        if (selectedLanguage === "Tamil (தமிழ்)") {
          utterance.lang = 'ta-IN';
        } else if (selectedLanguage === "Hindi (हिंदी)") {
          utterance.lang = 'hi-IN';
        }
        
        utterance.rate = 0.9;
        utterance.pitch = 1.0;
        window.speechSynthesis.speak(utterance);
      }

      setStatus(LANGUAGES[selectedLanguage].ready);
    } catch (err) {
      console.error("Pipeline failed", err);
      setStatus(LANGUAGES[selectedLanguage].error);
    } finally {
      setIsProcessing(false);
    }
  };

  return (
    <div className="container">
      <header className="header">
        <h1 className="title">🎙️ सरकारी योजना सहायक</h1>
        <p className="subtitle">Tamil & Hindi Voice-First AI Agent</p>
      </header>

      <div className="language-selector">
        <label htmlFor="language">भाषा चुनें / மொழியைத் தேர்ந்தெடுக்கவும்:</label>
        <select 
          id="language"
          value={selectedLanguage} 
          onChange={(e) => setSelectedLanguage(e.target.value)}
        >
          <option value="Tamil (தமிழ்)">Tamil (தமிழ்)</option>
          <option value="Hindi (हिंदी)">Hindi (हिंदी)</option>
        </select>
      </div>

      <div className="controls">
        <button
          className={`mic-button ${isRecording ? 'recording' : ''}`}
          onClick={isRecording ? stopRecording : startRecording}
          disabled={isProcessing}
        >
          {isRecording ? (
            <svg viewBox="0 0 24 24">
              <rect x="6" y="4" width="12" height="16" rx="2"/>
            </svg>
          ) : (
            <svg viewBox="0 0 24 24">
              <path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z"/>
              <path d="M19 10v2a7 7 0 0 1-14 0v-2"/>
              <line x1="12" y1="19" x2="12" y2="23"/>
              <line x1="8" y1="23" x2="16" y2="23"/>
            </svg>
          )}
        </button>
        
        <div className="status">{status}</div>
      </div>

      <div className="messages">
        {messages.length === 0 ? (
          <div className="empty-state">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" />
            </svg>
            <p>Click the microphone to start</p>
          </div>
        ) : (
          messages.map((msg, i) => (
            <div key={i} className={`message ${msg.role}`}>
              <div className="message-role">{msg.role === 'user' ? 'You' : 'Agent'}</div>
              <div className="message-content">{msg.content}</div>
            </div>
          ))
        )}
      </div>
    </div>
  );
}

export default App;

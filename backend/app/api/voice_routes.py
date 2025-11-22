"""
Voice Transcription API Routes
Handles voice-to-text using OpenAI Whisper
"""
from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from app.config import settings
import tempfile
import os

try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    OpenAI = None

router = APIRouter(prefix="/api/voice", tags=["voice"])


@router.post("/transcribe")
async def transcribe_audio(
    audio: UploadFile = File(...),
    language: str | None = None
):
    """
    Transcribe audio to text using OpenAI Whisper
    
    Supports multi-language: Arabic, English, Hindi, Urdu, etc.
    Whisper auto-detects language if not specified.
    
    Args:
        audio: Audio file (webm, mp3, wav, etc.)
        language: Optional language code (e.g., "ar" for Arabic, "en" for English)
    
    Returns:
        {
            "text": "transcribed text",
            "language": "detected language",
            "confidence": 0.95
        }
    """
    if not OPENAI_AVAILABLE:
        raise HTTPException(
            status_code=503,
            detail="OpenAI not installed. Install with: pip install openai"
        )
    
    if not settings.OPENAI_API_KEY:
        raise HTTPException(
            status_code=503,
            detail="OpenAI API key not configured. Set OPENAI_API_KEY environment variable."
        )
    
    # Create OpenAI client
    client = OpenAI(api_key=settings.OPENAI_API_KEY)
    
    try:
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(audio.filename)[1]) as tmp_file:
            content = await audio.read()
            tmp_file.write(content)
            tmp_file_path = tmp_file.name
        
        # Transcribe using Whisper
        with open(tmp_file_path, "rb") as audio_file:
            transcription = client.audio.transcriptions.create(
                model="whisper-1",
                file=audio_file,
                language=language,  # None = auto-detect
                response_format="verbose_json"
            )
        
        # Clean up temporary file
        os.unlink(tmp_file_path)
        
        return JSONResponse({
            "text": transcription.text,
            "language": transcription.language if hasattr(transcription, "language") else "unknown",
            "duration": transcription.duration if hasattr(transcription, "duration") else None
        })
    
    except Exception as e:
        # Clean up on error
        if 'tmp_file_path' in locals() and os.path.exists(tmp_file_path):
            os.unlink(tmp_file_path)
        raise HTTPException(
            status_code=500,
            detail=f"Transcription failed: {str(e)}"
        )


@router.get("/health")
async def voice_health():
    """Check if voice API is available"""
    return {
        "openai_available": OPENAI_AVAILABLE,
        "whisper_configured": OPENAI_AVAILABLE and settings.OPENAI_API_KEY is not None,
        "supported_languages": [
            "ar",  # Arabic
            "en",  # English
            "hi",  # Hindi
            "ur",  # Urdu
            "es",  # Spanish
            "fr",  # French
            "de",  # German
            "zh",  # Chinese
            # ... and 90+ more languages supported by Whisper
        ]
    }

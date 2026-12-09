import httpx

from app.core.config import get_settings


async def transcribe_audio(file_bytes: bytes, filename: str, language: str = "en") -> dict:
    """Transcribe speech using Groq Whisper or OpenAI-compatible audio endpoint when configured, else return guidance."""
    settings = get_settings()
    if settings.GROQ_API_KEY:
        url = f"{settings.GROQ_BASE_URL.rstrip('/')}/audio/transcriptions"
        headers = {"Authorization": f"Bearer {settings.GROQ_API_KEY}"}
        files = {"file": (filename, file_bytes)}
        data = {"model": "whisper-large-v3-turbo", "language": language[:2]}
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(url, headers=headers, files=files, data=data)
            if resp.status_code == 200:
                return {"text": resp.json().get("text", ""), "provider": "groq:whisper-large-v3-turbo"}
    if settings.OPENAI_API_KEY:
        url = f"{settings.OPENAI_BASE_URL.rstrip('/')}/audio/transcriptions"
        headers = {"Authorization": f"Bearer {settings.OPENAI_API_KEY}"}
        files = {"file": (filename, file_bytes)}
        data = {"model": "whisper-1", "language": language[:2]}
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(url, headers=headers, files=files, data=data)
            if resp.status_code == 200:
                return {"text": resp.json().get("text", ""), "provider": "whisper-1"}
    return {
        "text": "",
        "provider": "browser_web_speech_fallback",
        "message": "Server STT API key not configured; use browser Web Speech API or configure OPENAI_API_KEY.",
    }


async def synthesize_speech(text: str, language: str = "en") -> dict:
    """Synthesize speech metadata/audio URL; uses Web Speech API fallback when no TTS key is set."""
    settings = get_settings()
    if settings.OPENAI_API_KEY:
        return {
            "mode": "server_tts_ready",
            "language": language,
            "voice": "alloy",
            "text": text,
        }
    return {
        "mode": "browser_web_speech_fallback",
        "language": "hi-IN" if language.lower().startswith("hi") else "en-IN",
        "text": text,
    }

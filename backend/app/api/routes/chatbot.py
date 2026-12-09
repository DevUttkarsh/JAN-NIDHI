from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, Request, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ai.chatbot_service import handle_chat_query
from app.ai.speech_service import synthesize_speech, transcribe_audio
from app.api.dependencies import get_optional_current_user
from app.database.connection import get_db
from app.models import ChatbotConversation, ChatbotMessage, User
from app.schemas.chatbot import ChatQueryRequest, ChatQueryResponse, TextToSpeechRequest
from app.services.rate_limiter import enforce_chatbot_rate_limit

router = APIRouter(prefix="/chatbot", tags=["JAN NIDHI AI Assistant"])


@router.post("/query", response_model=ChatQueryResponse)
async def query_assistant(
    payload: ChatQueryRequest,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_optional_current_user),
):
    enforce_chatbot_rate_limit(
        db,
        request=request,
        user_id=str(current_user.id) if current_user else None,
    )
    user_role = current_user.role.code if (current_user and current_user.role) else "guest"
    user_name = current_user.full_name if current_user else None
    return await handle_chat_query(
        db,
        message=payload.message,
        language=payload.language,
        session_token=payload.session_token,
        conversation_id=payload.conversation_id,
        user_role=user_role,
        user_name=user_name,
    )


@router.get("/conversations/{conversation_id}")
def get_conversation_history(conversation_id: UUID, db: Session = Depends(get_db)):
    conv = db.get(ChatbotConversation, conversation_id)
    if not conv:
        return {"messages": []}
    msgs = list(
        db.scalars(
            select(ChatbotMessage)
            .where(ChatbotMessage.conversation_id == conv.id)
            .order_by(ChatbotMessage.created_at)
        ).all()
    )
    return {
        "conversation_id": str(conv.id),
        "language": conv.language,
        "messages": [
            {
                "id": str(m.id),
                "role": m.role,
                "content": m.content,
                "language": m.language,
                "citations": m.citations_json,
                "created_at": m.created_at.isoformat(),
            }
            for m in msgs
        ],
    }


@router.post("/stt")
async def speech_to_text(
    audio: UploadFile = File(...),
    language: str = Form(default="en"),
):
    content = await audio.read()
    return await transcribe_audio(content, audio.filename or "audio.webm", language=language)


@router.post("/tts")
async def text_to_speech(payload: TextToSpeechRequest):
    return await synthesize_speech(payload.text, language=payload.language)

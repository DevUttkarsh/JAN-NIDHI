from uuid import UUID

from pydantic import AliasChoices, BaseModel, Field


class ChatQueryRequest(BaseModel):
    message: str = Field(
        min_length=1,
        max_length=2000,
        validation_alias=AliasChoices("message", "question"),
    )
    language: str = Field(default="en", min_length=2, max_length=12)
    session_token: str | None = None
    conversation_id: UUID | None = None


class ChatCitationSchema(BaseModel):
    title: str
    source_name: str | None = None
    source_url: str | None = None
    record_type: str
    record_id: str | None = None
    last_synced_at: str | None = None


class ChatQueryResponse(BaseModel):
    conversation_id: UUID
    session_token: str
    language: str
    answer: str
    citations: list[ChatCitationSchema]
    sql_context: dict | None = None
    provider_used: str


class TextToSpeechRequest(BaseModel):
    text: str = Field(min_length=1, max_length=2000)
    language: str = Field(default="en", min_length=2, max_length=12)

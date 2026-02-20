import json
from datetime import datetime
from typing import Optional, List, Any
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from pydantic import BaseModel, ConfigDict, field_validator
from database import Base


class AgentConversation(Base):
    __tablename__ = "agent_conversations"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=True, index=True)
    agent_type = Column(String(50), nullable=False)
    title = Column(String(255))
    messages = Column(Text, default="[]")  # JSON stored as Text
    summary = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    product = relationship("Product", back_populates="conversations")

    def get_messages(self) -> List[dict]:
        if self.messages:
            return json.loads(self.messages)
        return []

    def set_messages(self, messages: List[dict]):
        self.messages = json.dumps(messages)


# --- Pydantic Schemas ---

class MessageCreate(BaseModel):
    role: str  # "user" or "assistant"
    content: str


class ConversationCreate(BaseModel):
    product_id: Optional[int] = None
    agent_type: str
    title: Optional[str] = None
    messages: Optional[List[dict]] = []
    summary: Optional[str] = None


class ConversationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    product_id: Optional[int] = None
    agent_type: str
    title: Optional[str] = None
    messages: Optional[Any] = None
    summary: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    @field_validator("messages", mode="before")
    @classmethod
    def parse_messages(cls, v):
        if isinstance(v, str):
            try:
                return json.loads(v)
            except (json.JSONDecodeError, TypeError):
                return []
        return v or []

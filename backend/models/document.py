from datetime import datetime
from typing import Optional
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from pydantic import BaseModel, ConfigDict
from database import Base


class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=True, index=True)
    title = Column(String(255), nullable=False)
    doc_type = Column(String(100))
    content = Column(Text)
    file_name = Column(String(255))
    status = Column(String(50), default="Draft")
    created_by = Column(String(255))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    product = relationship("Product", back_populates="documents")


# --- Pydantic Schemas ---

class DocumentCreate(BaseModel):
    product_id: Optional[int] = None
    title: str
    doc_type: Optional[str] = None
    content: Optional[str] = None
    file_name: Optional[str] = None
    status: Optional[str] = "Draft"
    created_by: Optional[str] = None


class DocumentUpdate(BaseModel):
    title: Optional[str] = None
    doc_type: Optional[str] = None
    content: Optional[str] = None
    file_name: Optional[str] = None
    status: Optional[str] = None
    created_by: Optional[str] = None


class DocumentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    product_id: Optional[int] = None
    title: str
    doc_type: Optional[str] = None
    content: Optional[str] = None
    file_name: Optional[str] = None
    status: Optional[str] = None
    created_by: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

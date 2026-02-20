from datetime import datetime, date
from typing import Optional
from sqlalchemy import Column, Integer, String, Float, Text, DateTime, Date, ForeignKey
from sqlalchemy.orm import relationship
from pydantic import BaseModel, ConfigDict
from database import Base


class Workflow(Base):
    __tablename__ = "workflows"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text)
    stage = Column(String(100))
    status = Column(String(50), default="Pending")
    priority = Column(Integer, default=3)
    due_date = Column(Date)
    assigned_to = Column(String(255))
    completion_percentage = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    product = relationship("Product", back_populates="workflows")


# --- Pydantic Schemas ---

class WorkflowCreate(BaseModel):
    product_id: int
    title: str
    description: Optional[str] = None
    stage: Optional[str] = None
    status: Optional[str] = "Pending"
    priority: Optional[int] = 3
    due_date: Optional[date] = None
    assigned_to: Optional[str] = None
    completion_percentage: Optional[float] = 0.0


class WorkflowUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    stage: Optional[str] = None
    status: Optional[str] = None
    priority: Optional[int] = None
    due_date: Optional[date] = None
    assigned_to: Optional[str] = None
    completion_percentage: Optional[float] = None


class WorkflowResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    product_id: int
    title: str
    description: Optional[str] = None
    stage: Optional[str] = None
    status: Optional[str] = None
    priority: Optional[int] = None
    due_date: Optional[date] = None
    assigned_to: Optional[str] = None
    completion_percentage: Optional[float] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

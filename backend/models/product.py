from datetime import datetime
from typing import Optional
from sqlalchemy import Column, Integer, String, Float, Text, DateTime
from sqlalchemy.orm import relationship
from pydantic import BaseModel, ConfigDict
from database import Base


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    category = Column(String(100))
    stage = Column(String(100))
    description = Column(Text)
    therapeutic_area = Column(String(255))
    target_population = Column(String(255))
    regulatory_pathway = Column(String(100))
    regulatory_status = Column(String(255))
    market_size_million = Column(Float)
    competitive_landscape = Column(Text)
    risk_level = Column(String(50))
    risk_score = Column(Float)
    priority = Column(Integer, default=3)
    lead_researcher = Column(String(255))
    team_size = Column(Integer)
    budget_million = Column(Float)
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    workflows = relationship("Workflow", back_populates="product", cascade="all, delete-orphan")
    conversations = relationship("AgentConversation", back_populates="product", cascade="all, delete-orphan")
    documents = relationship("Document", back_populates="product", cascade="all, delete-orphan")


# --- Pydantic Schemas ---

class ProductCreate(BaseModel):
    name: str
    category: Optional[str] = None
    stage: Optional[str] = None
    description: Optional[str] = None
    therapeutic_area: Optional[str] = None
    target_population: Optional[str] = None
    regulatory_pathway: Optional[str] = None
    regulatory_status: Optional[str] = None
    market_size_million: Optional[float] = None
    competitive_landscape: Optional[str] = None
    risk_level: Optional[str] = None
    risk_score: Optional[float] = None
    priority: Optional[int] = 3
    lead_researcher: Optional[str] = None
    team_size: Optional[int] = None
    budget_million: Optional[float] = None
    notes: Optional[str] = None


class ProductUpdate(BaseModel):
    name: Optional[str] = None
    category: Optional[str] = None
    stage: Optional[str] = None
    description: Optional[str] = None
    therapeutic_area: Optional[str] = None
    target_population: Optional[str] = None
    regulatory_pathway: Optional[str] = None
    regulatory_status: Optional[str] = None
    market_size_million: Optional[float] = None
    competitive_landscape: Optional[str] = None
    risk_level: Optional[str] = None
    risk_score: Optional[float] = None
    priority: Optional[int] = None
    lead_researcher: Optional[str] = None
    team_size: Optional[int] = None
    budget_million: Optional[float] = None
    notes: Optional[str] = None


class ProductResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    category: Optional[str] = None
    stage: Optional[str] = None
    description: Optional[str] = None
    therapeutic_area: Optional[str] = None
    target_population: Optional[str] = None
    regulatory_pathway: Optional[str] = None
    regulatory_status: Optional[str] = None
    market_size_million: Optional[float] = None
    competitive_landscape: Optional[str] = None
    risk_level: Optional[str] = None
    risk_score: Optional[float] = None
    priority: Optional[int] = None
    lead_researcher: Optional[str] = None
    team_size: Optional[int] = None
    budget_million: Optional[float] = None
    notes: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

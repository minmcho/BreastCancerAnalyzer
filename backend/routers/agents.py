import json
from typing import Optional, Dict, Any, List
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel
from database import get_db
from models.agent_conversation import AgentConversation, ConversationCreate, ConversationResponse
from agents.regulatory_agent import RegulatoryAgent
from agents.clinical_agent import ClinicalAgent
from agents.market_agent import MarketAgent
from agents.risk_agent import RiskAgent

router = APIRouter(prefix="/agents", tags=["Agents"])


# --- Request / Response Schemas ---

class AnalyzeRequest(BaseModel):
    product_id: Optional[int] = None
    query: str
    context: Optional[Dict[str, Any]] = {}


# --- Streaming helper ---

def _make_streaming_response(agent_generator):
    """Wrap an async generator into a StreamingResponse with SSE headers."""
    return StreamingResponse(
        agent_generator,
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


# --- Regulatory Agent Endpoint ---

@router.post("/regulatory/analyze")
async def regulatory_analyze(payload: AnalyzeRequest):
    """Stream a regulatory affairs analysis using the RegulatoryAgent."""
    try:
        agent = RegulatoryAgent()
    except ValueError as exc:
        raise HTTPException(status_code=500, detail=str(exc))

    async def generate():
        async for chunk in agent.stream_analysis(
            query=payload.query,
            context=payload.context or {},
        ):
            yield chunk

    return _make_streaming_response(generate())


# --- Clinical Agent Endpoint ---

@router.post("/clinical/analyze")
async def clinical_analyze(payload: AnalyzeRequest):
    """Stream a clinical development analysis using the ClinicalAgent."""
    try:
        agent = ClinicalAgent()
    except ValueError as exc:
        raise HTTPException(status_code=500, detail=str(exc))

    async def generate():
        async for chunk in agent.stream_analysis(
            query=payload.query,
            context=payload.context or {},
        ):
            yield chunk

    return _make_streaming_response(generate())


# --- Market Agent Endpoint ---

@router.post("/market/analyze")
async def market_analyze(payload: AnalyzeRequest):
    """Stream a market and commercial analysis using the MarketAgent."""
    try:
        agent = MarketAgent()
    except ValueError as exc:
        raise HTTPException(status_code=500, detail=str(exc))

    async def generate():
        async for chunk in agent.stream_analysis(
            query=payload.query,
            context=payload.context or {},
        ):
            yield chunk

    return _make_streaming_response(generate())


# --- Risk Agent Endpoint ---

@router.post("/risk/analyze")
async def risk_analyze(payload: AnalyzeRequest):
    """Stream a risk assessment using the RiskAgent."""
    try:
        agent = RiskAgent()
    except ValueError as exc:
        raise HTTPException(status_code=500, detail=str(exc))

    async def generate():
        async for chunk in agent.stream_analysis(
            query=payload.query,
            context=payload.context or {},
        ):
            yield chunk

    return _make_streaming_response(generate())


# --- Conversation Management Endpoints ---

@router.post("/conversations", response_model=ConversationResponse, status_code=201)
def save_conversation(payload: ConversationCreate, db: Session = Depends(get_db)):
    """Persist a completed agent conversation to the database."""
    conversation = AgentConversation(
        product_id=payload.product_id,
        agent_type=payload.agent_type,
        title=payload.title,
        summary=payload.summary,
    )
    # Store messages as JSON string
    messages = payload.messages or []
    conversation.set_messages(messages)

    db.add(conversation)
    db.commit()
    db.refresh(conversation)
    return conversation


@router.get("/conversations", response_model=List[ConversationResponse])
def list_conversations(
    agent_type: Optional[str] = None,
    product_id: Optional[int] = None,
    db: Session = Depends(get_db),
):
    """List all saved agent conversations with optional filters."""
    query = db.query(AgentConversation)
    if agent_type:
        query = query.filter(AgentConversation.agent_type == agent_type)
    if product_id:
        query = query.filter(AgentConversation.product_id == product_id)
    return query.order_by(AgentConversation.created_at.desc()).all()


@router.get("/conversations/{conversation_id}", response_model=ConversationResponse)
def get_conversation(conversation_id: int, db: Session = Depends(get_db)):
    """Retrieve a single conversation by ID."""
    conversation = db.query(AgentConversation).filter(AgentConversation.id == conversation_id).first()
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return conversation


@router.delete("/conversations/{conversation_id}", status_code=204)
def delete_conversation(conversation_id: int, db: Session = Depends(get_db)):
    """Delete a saved conversation."""
    conversation = db.query(AgentConversation).filter(AgentConversation.id == conversation_id).first()
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    db.delete(conversation)
    db.commit()

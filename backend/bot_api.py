#!/usr/bin/env python3
"""
FastAPI endpoints for the conversational bot system
"""

# Must stay first: bot_service and rag_system print emoji while they load, so
# the standard streams need to carry non-ASCII before those imports run.
import console_encoding  # noqa: E402,F401

from fastapi import FastAPI, HTTPException, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import logging
import json

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv(override=True)

from bot_models import (
    BotResponse, ConversationMessage, DisputeTicket, CandidateProfile,
    VoiceRequest, VoiceResponse, RecommendationRequest
)
from bot_service import bot_service
from dispute_manager import dispute_manager
from rag_system import rag_system

app = FastAPI(title="Conversational & Dispute Bot API", version="2.0.0")

# CORS middleware configuration from environment
cors_origins_env = os.environ.get("CORS_ORIGINS", "http://localhost:3000,http://localhost:5173")
allow_origins = [orig.strip() for orig in cors_origins_env.split(",") if orig.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allow_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request/Response models
class ChatRequest(BaseModel):
    user_id: str
    message: str
    conversation_id: Optional[str] = None
    language: str = "en"

class ChatResponse(BaseModel):
    response: BotResponse
    conversation_id: str

class DisputeRequest(BaseModel):
    user_id: str
    dispute_type: str
    description: str
    evidence: List[Dict[str, Any]] = []
    conversation_id: Optional[str] = None

class ProfileRequest(BaseModel):
    user_id: str
    resume_data: Dict[str, Any]
    consent_level: str = "basic"

# Utility functions
def get_user_id_from_request(request: Request) -> str:
    """Extract user ID from request headers or use default"""
    # In production, this would extract from JWT token or session
    return request.headers.get("X-User-ID", "default_user")

def log_request(request: Request, endpoint: str, details: Dict[str, Any] = None):
    """Log API requests for audit trail"""
    logging.info(f"API Request: {endpoint} - {request.client.host} - {details or {}}")

# API Endpoints

@app.get("/")
async def root():
    """Health check endpoint"""
    return {"message": "Conversational & Dispute Bot API is running!", "version": "1.0.0"}

@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest, http_request: Request = None):
    """Main chat endpoint for bot conversations"""
    try:
        log_request(http_request, "/chat", {"user_id": request.user_id, "message_length": len(request.message)})
        
        # Process message through bot service
        response = bot_service.process_message(
            user_id=request.user_id,
            message=request.message,
            conversation_id=request.conversation_id,
            language=request.language
        )
        
        return ChatResponse(
            response=response,
            conversation_id=response.conversation_id
        )
        
    except Exception as e:
        logging.error(f"❌ Error in chat endpoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/conversation/{conversation_id}")
async def get_conversation(conversation_id: str, http_request: Request = None):
    """Get conversation history"""
    try:
        log_request(http_request, f"/conversation/{conversation_id}")
        
        messages = bot_service.get_conversation_history(conversation_id)
        return {"conversation_id": conversation_id, "messages": messages}
        
    except Exception as e:
        logging.error(f"❌ Error getting conversation: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/dispute")
async def create_dispute(request: DisputeRequest, http_request: Request = None):
    """Create a new dispute ticket with enhanced management"""
    try:
        log_request(http_request, "/dispute", {"user_id": request.user_id, "dispute_type": request.dispute_type})
        
        # Create dispute ticket using dispute manager
        dispute_ticket = dispute_manager.create_dispute_ticket(
            user_id=request.user_id,
            dispute_type=request.dispute_type,
            description=request.description,
            evidence=request.evidence,
            conversation_id=request.conversation_id
        )
        
        return {
            "ticket_id": dispute_ticket.id,
            "status": dispute_ticket.status,
            "priority": dispute_ticket.priority.value,
            "sla_deadline": dispute_ticket.sla_deadline,
            "message": f"Dispute ticket created successfully. Ticket ID: {dispute_ticket.id[:8]}"
        }
        
    except Exception as e:
        logging.error(f"❌ Error creating dispute: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/dispute/{ticket_id}")
async def get_dispute(ticket_id: str, http_request: Request = None):
    """Get dispute ticket details with comprehensive report"""
    try:
        log_request(http_request, f"/dispute/{ticket_id}")
        
        report = dispute_manager.generate_dispute_report(ticket_id)
        if not report:
            raise HTTPException(status_code=404, detail="Dispute ticket not found")
        
        return report
        
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"❌ Error getting dispute: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/profile")
async def create_profile(request: ProfileRequest, http_request: Request = None):
    """Create or update candidate profile"""
    try:
        log_request(http_request, "/profile", {"user_id": request.user_id})
        
        profile = bot_service.create_candidate_profile(
            user_id=request.user_id,
            resume_data=request.resume_data
        )
        
        return {"message": "Profile created successfully", "user_id": request.user_id}
        
    except Exception as e:
        logging.error(f"❌ Error creating profile: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/profile/{user_id}")
async def get_profile(user_id: str, http_request: Request = None):
    """Get candidate profile"""
    try:
        log_request(http_request, f"/profile/{user_id}")
        
        profile = bot_service.get_candidate_profile(user_id)
        if not profile:
            raise HTTPException(status_code=404, detail="Profile not found")
        
        # Return only consented data
        return {
            "user_id": profile.user_id,
            "consent_level": profile.consent_level,
            "unique_skills": profile.unique_skills,
            "performance_breakdown": profile.performance_breakdown
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"❌ Error getting profile: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/voice")
async def process_voice(request: VoiceRequest, http_request: Request = None):
    """Process voice input (placeholder for STT/TTS integration)"""
    try:
        log_request(http_request, "/voice", {"language": request.language})
        
        # Placeholder for voice processing
        # In production, this would:
        # 1. Convert audio to text using STT
        # 2. Process the text message
        # 3. Convert response back to audio using TTS
        
        return VoiceResponse(
            transcript="Voice processing not yet implemented",
            confidence=0.0,
            language_detected=request.language,
            bot_response="Voice features are coming soon!"
        )
        
    except Exception as e:
        logging.error(f"❌ Error processing voice: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/disputes/user/{user_id}")
async def get_user_disputes(user_id: str, http_request: Request = None):
    """Get all disputes for a user"""
    try:
        log_request(http_request, f"/disputes/user/{user_id}")
        
        tickets = dispute_manager.get_user_tickets(user_id)
        return {"tickets": tickets, "count": len(tickets)}
        
    except Exception as e:
        logging.error(f"❌ Error getting user disputes: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/disputes/overdue")
async def get_overdue_disputes(http_request: Request = None):
    """Get all overdue disputes (admin only)"""
    try:
        log_request(http_request, "/disputes/overdue")
        
        overdue_tickets = dispute_manager.get_overdue_tickets()
        return {"overdue_tickets": overdue_tickets, "count": len(overdue_tickets)}
        
    except Exception as e:
        logging.error(f"❌ Error getting overdue disputes: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/dispute/{ticket_id}/assign")
async def assign_dispute(ticket_id: str, reviewer_id: str, http_request: Request = None):
    """Assign dispute to reviewer (admin only)"""
    try:
        log_request(http_request, f"/dispute/{ticket_id}/assign", {"reviewer_id": reviewer_id})
        
        success = dispute_manager.assign_ticket(ticket_id, reviewer_id)
        if not success:
            raise HTTPException(status_code=404, detail="Dispute ticket not found")
        
        return {"message": f"Dispute {ticket_id} assigned to reviewer {reviewer_id}"}
        
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"❌ Error assigning dispute: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/dispute/{ticket_id}/resolve")
async def resolve_dispute(ticket_id: str, resolution: str, reviewer_id: str, http_request: Request = None):
    """Resolve dispute (admin only)"""
    try:
        log_request(http_request, f"/dispute/{ticket_id}/resolve", {"reviewer_id": reviewer_id})
        
        success = dispute_manager.resolve_ticket(ticket_id, resolution, reviewer_id)
        if not success:
            raise HTTPException(status_code=404, detail="Dispute ticket not found")
        
        return {"message": f"Dispute {ticket_id} resolved by reviewer {reviewer_id}"}
        
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"❌ Error resolving dispute: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/audit-logs")
async def get_audit_logs(user_id: Optional[str] = None, resource_id: Optional[str] = None, http_request: Request = None):
    """Get audit logs with enhanced filtering"""
    try:
        log_request(http_request, "/audit-logs", {"user_id": user_id, "resource_id": resource_id})
        
        logs = dispute_manager.get_audit_logs(user_id=user_id, resource_id=resource_id)
        return {"logs": logs, "count": len(logs)}
        
    except Exception as e:
        logging.error(f"❌ Error getting audit logs: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "rag_system": "loaded" if rag_system.model else "fallback",
        "conversations": len(bot_service.conversations),
        "dispute_tickets": len(bot_service.dispute_tickets),
        "candidate_profiles": len(bot_service.candidate_profiles)
    }

# Error handlers
def _exception_detail(exc: Exception) -> str:
    """Readable detail for any exception.

    The 500 handler also receives exceptions that are not HTTPException and
    therefore carry no .detail attribute. Reading it unconditionally raised a
    second error inside the handler, which replaced the real cause with a
    confusing "'AttributeError' object has no attribute 'detail'".
    """
    detail = getattr(exc, "detail", None)
    if detail:
        return str(detail)
    return f"{type(exc).__name__}: {exc}" if str(exc) else type(exc).__name__


@app.exception_handler(404)
async def not_found_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=404,
        content={"error": "Not found", "detail": _exception_detail(exc)}
    )

@app.exception_handler(500)
async def internal_error_handler(request: Request, exc: Exception):
    logging.exception("Unhandled error on %s", getattr(request, "url", "?"))
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error", "detail": _exception_detail(exc)}
    )

if __name__ == "__main__":
    import uvicorn
    logging.basicConfig(level=logging.INFO)
    port = int(os.environ.get("BOT_API_PORT", 8001))
    uvicorn.run(app, host="0.0.0.0", port=port)

#!/usr/bin/env python3
"""
Data models for the Conversational & Dispute Bot system
"""

from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional, Union
from datetime import datetime
from enum import Enum
import uuid

class ResponseType(str, Enum):
    ANSWER = "answer"
    EXPLANATION = "explanation"
    DISPUTE_TICKET = "dispute_ticket"
    ESCALATION = "escalation"

class ReasonType(str, Enum):
    SKILLS_MISMATCH = "skills_mismatch"
    SCORE_BELOW_THRESHOLD = "score_below_threshold"
    LOCATION_PREFERENCE = "location_preference"
    MISSING_DOCUMENT = "missing_document"
    OTHER = "other"

class MetricType(str, Enum):
    SKILLS = "skills"
    SCORE = "score"
    LOCATION = "location"
    DOCUMENT = "document"

class ActionType(str, Enum):
    SUBMIT_DISPUTE = "submit_dispute"
    REQUEST_MORE_INFO = "request_more_info"
    ESCALATE_TO_HUMAN = "escalate_to_human"

class DisputeType(str, Enum):
    SCORING = "scoring"
    MISCONDUCT = "misconduct"
    TECHNICAL_ISSUE = "technical_issue"
    MISSING_DOCUMENT = "missing_document"
    OTHER = "other"

class PriorityLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"

class Evidence(BaseModel):
    source_id: str
    doc_title: str
    doc_timestamp: str
    snippet: str

class Reason(BaseModel):
    reason_type: ReasonType
    metric: MetricType
    value: Union[str, float, int]
    threshold_or_expected: Union[str, float, int]
    evidence: List[Evidence]
    confidence_score: float = Field(ge=0.0, le=1.0)

class Action(BaseModel):
    action: ActionType
    details: str

class Provenance(BaseModel):
    source_id: str
    doc_title: str
    url_or_path: str
    last_updated: str

class BotResponse(BaseModel):
    response_type: ResponseType
    summary: str
    reasons: List[Reason] = []
    actions: List[Action] = []
    provenance: List[Provenance] = []
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat())
    conversation_id: str = Field(default_factory=lambda: str(uuid.uuid4()))

class ConversationMessage(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    conversation_id: str
    user_id: str
    message_type: str  # "text", "voice", "system"
    content: str
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat())
    language: str = "en"
    confidence: Optional[float] = None
    attachments: List[Dict[str, Any]] = []

class DisputeTicket(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    conversation_id: str
    dispute_type: DisputeType
    description: str
    evidence: List[Dict[str, Any]] = []
    status: str = "open"  # "open", "in_review", "resolved", "closed"
    priority: PriorityLevel = PriorityLevel.MEDIUM
    created_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())
    assigned_to: Optional[str] = None
    sla_deadline: Optional[str] = None
    resolution: Optional[str] = None
    human_reviewer_id: Optional[str] = None

class CandidateProfile(BaseModel):
    user_id: str
    resume_data: Dict[str, Any]
    test_results: List[Dict[str, Any]] = []
    application_metadata: Dict[str, Any] = {}
    consent_level: str = "basic"  # "basic", "full", "none"
    unique_skills: List[str] = []
    performance_breakdown: Dict[str, Any] = {}

class RAGDocument(BaseModel):
    doc_id: str
    chunk_id: str
    title: str
    content: str
    doc_type: str  # "faq", "rubric", "policy", "test_key"
    last_updated: str
    version: str
    url_or_path: str
    embedding: Optional[List[float]] = None

class AuditLog(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat())
    user_id: str
    action: str
    resource_type: str
    resource_id: str
    details: Dict[str, Any]
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None

class VoiceRequest(BaseModel):
    audio_data: str  # Base64 encoded audio
    language: str = "en"
    conversation_id: str

class VoiceResponse(BaseModel):
    transcript: str
    confidence: float
    language_detected: str
    bot_response: str
    audio_response: Optional[str] = None  # Base64 encoded audio

class RecommendationRequest(BaseModel):
    company_id: int
    parsed_resume: Dict[str, Any]
    missing_skills: Optional[List[str]] = None

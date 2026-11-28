#!/usr/bin/env python3
"""
Core bot service for handling conversations, disputes, and responses.
Uses Google Gemini AI with RAG (Retrieval-Augmented Generation) context
for intelligent, context-aware answers without hardcoding.
"""

import os
import json
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import uuid
from dotenv import load_dotenv

# Load environment variables
load_dotenv(override=True)

from bot_models import (
    BotResponse, ConversationMessage, DisputeTicket, CandidateProfile,
    ResponseType, ReasonType, MetricType, ActionType, DisputeType,
    PriorityLevel, Evidence, Reason, Action, Provenance
)
from rag_system import rag_system

# Initialize Gemini if API key is present
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
gemini_model = None

if GEMINI_API_KEY:
    try:
        import google.generativeai as genai
        genai.configure(api_key=GEMINI_API_KEY)
        model_name = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash")
        gemini_model = genai.GenerativeModel(model_name)
        logging.info(f"✅ Gemini AI model ({model_name}) initialized for Bot Service")
    except Exception as e:
        logging.warning(f"⚠️ Failed to initialize Gemini model: {e}")
        gemini_model = None

class BotService:
    def __init__(self):
        self.conversations: Dict[str, List[ConversationMessage]] = {}
        self.dispute_tickets: Dict[str, DisputeTicket] = {}
        self.candidate_profiles: Dict[str, CandidateProfile] = {}
        self.audit_logs: List[Dict[str, Any]] = []
        
        # Initialize RAG system
        rag_system.load_documents()
        
        logging.info("✅ Bot service initialized (AI & RAG powered)")
    
    def process_message(self, user_id: str, message: str, conversation_id: str = None, 
                       language: str = "en") -> BotResponse:
        """Process a user message and generate appropriate response"""
        try:
            # Create or get conversation
            if not conversation_id:
                conversation_id = str(uuid.uuid4())
            
            if conversation_id not in self.conversations:
                self.conversations[conversation_id] = []
            
            # Store user message
            user_message = ConversationMessage(
                conversation_id=conversation_id,
                user_id=user_id,
                message_type="text",
                content=message,
                language=language
            )
            self.conversations[conversation_id].append(user_message)
            
            # Analyze message intent
            intent = self._analyze_intent(message)
            
            # Generate response based on intent
            if intent == "dispute":
                response = self._handle_dispute_request(message, user_id, conversation_id)
            elif intent == "escalation":
                response = self._handle_escalation_request(message, user_id, conversation_id)
            elif intent == "question":
                response = self._handle_question(message, user_id, conversation_id)
            else:
                response = self._handle_general_query(message, user_id, conversation_id)
            
            # Store bot response
            bot_message = ConversationMessage(
                conversation_id=conversation_id,
                user_id="bot",
                message_type="system",
                content=response.summary,
                language=language
            )
            self.conversations[conversation_id].append(bot_message)
            
            # Log audit trail
            self._log_audit(user_id, "message_processed", "conversation", conversation_id, {
                "message": message,
                "intent": intent,
                "response_type": response.response_type
            })
            
            return response
            
        except Exception as e:
            logging.error(f"❌ Error processing message: {e}")
            return self._create_error_response(str(e), conversation_id)
    
    def _analyze_intent(self, message: str) -> str:
        """Analyze message intent using keyword matching and context"""
        message_lower = message.lower()
        
        logging.info(f"🔍 Analyzing intent for: '{message_lower}'")
        
        # Check for dispute keywords
        dispute_keywords = ["dispute", "appeal", "wrong result", "incorrect score", "unfair", "file dispute", "grievance"]
        if any(keyword in message_lower for keyword in dispute_keywords):
            logging.info("✅ Intent: dispute")
            return "dispute"
        
        # Check for escalation keywords
        escalation_keywords = ["human", "manager", "supervisor", "escalate", "speak to someone", "representative"]
        if any(keyword in message_lower for keyword in escalation_keywords):
            logging.info("✅ Intent: escalation")
            return "escalation"
        
        # Check for question patterns
        question_patterns = [
            "what", "how", "why", "when", "where", "?", "explain", "tell me",
            "i want to", "i need to", "not allocated", "how do i",
            "apply for", "internship", "application", "help me", "can you",
            "roadmap", "skill", "resume", "company", "interview"
        ]
        if any(pattern in message_lower for pattern in question_patterns):
            logging.info("✅ Intent: question")
            return "question"
        
        logging.info("✅ Intent: general")
        return "general"
    
    def _handle_question(self, message: str, user_id: str, conversation_id: str) -> BotResponse:
        """Handle questions using Gemini AI with RAG context"""
        try:
            # Retrieve RAG evidence
            evidence = rag_system.get_evidence(message, max_evidence=3)
            provenance = rag_system.get_provenance(message)
            
            # Get conversation history for context
            history = self.get_conversation_history(conversation_id)
            history_text = "\n".join([f"{msg.user_id}: {msg.content}" for msg in history[-5:]])
            
            # Generate AI response using Gemini if available
            ai_summary = self._generate_ai_response(message, evidence, history_text)
            
            if not ai_summary:
                # Fallback to evidence or default helpful response
                if evidence:
                    ai_summary = self._generate_summary_from_evidence(message, evidence)
                else:
                    ai_summary = (
                        "I'm here to help you navigate the InternSathi platform! You can explore partnering "
                        "companies, upload your resume for automated skill gap analysis, generate personalized "
                        "learning roadmaps, or raise a dispute if you have concerns about an assessment."
                    )
            
            return BotResponse(
                response_type=ResponseType.ANSWER,
                summary=ai_summary,
                reasons=[],
                actions=[],
                provenance=provenance,
                conversation_id=conversation_id
            )
            
        except Exception as e:
            logging.error(f"❌ Error handling question: {e}")
            return self._create_error_response(str(e), conversation_id)
    
    def _generate_ai_response(self, message: str, evidence: List[Evidence], history_text: str) -> Optional[str]:
        """Generate response using Gemini with RAG context"""
        if not gemini_model:
            return None
        
        try:
            evidence_context = "\n".join([f"- [{ev.doc_title}]: {ev.snippet}" for ev in evidence]) if evidence else "No direct documents matched."
            
            prompt = f"""You are the intelligent assistant for InternSathi, a comprehensive Government & Private Internship and Skill Recommendation Portal in India.
Your role is to help students with:
1. Finding internships and understanding eligibility/requirements.
2. Resume analysis, skill gap assessment, and AI-generated learning roadmaps.
3. Taking optional skill assessment tests.
4. Filing disputes or escalating issues with applications or scores.

Relevant Platform Documentation:
{evidence_context}

Recent Conversation Context:
{history_text}

User Question: {message}

Instructions:
- Provide a helpful, clear, concise, and professional answer (2-4 sentences max).
- If the question is about applying or getting roadmaps, guide them to select an organization, upload their resume, and view their personalized roadmap.
- If the question is about disputes, guide them to use the dispute option or escalate to a human reviewer.
- Do not make up non-existent features.
"""
            response = gemini_model.generate_content(prompt)
            if response and response.text:
                return response.text.strip()
        except Exception as e:
            logging.warning(f"⚠️ Gemini API call failed in BotService: {e}")
        
        return None
    
    def _handle_dispute_request(self, message: str, user_id: str, conversation_id: str) -> BotResponse:
        """Handle dispute requests"""
        try:
            # Create dispute ticket
            dispute_ticket = DisputeTicket(
                user_id=user_id,
                conversation_id=conversation_id,
                dispute_type=DisputeType.OTHER,
                description=message,
                priority=PriorityLevel.MEDIUM
            )
            
            self.dispute_tickets[dispute_ticket.id] = dispute_ticket
            
            return BotResponse(
                response_type=ResponseType.DISPUTE_TICKET,
                summary=f"I've created a dispute ticket (#{dispute_ticket.id[:8]}) for your concern. A reviewer will evaluate your case within 48 hours.",
                actions=[
                    Action(action=ActionType.SUBMIT_DISPUTE, details=f"Dispute ticket created: {dispute_ticket.id}"),
                    Action(action=ActionType.ESCALATE_TO_HUMAN, details="Ticket assigned to human reviewer queue")
                ],
                conversation_id=conversation_id
            )
            
        except Exception as e:
            logging.error(f"❌ Error handling dispute: {e}")
            return self._create_error_response(str(e), conversation_id)
    
    def _handle_escalation_request(self, message: str, user_id: str, conversation_id: str) -> BotResponse:
        """Handle escalation requests"""
        return BotResponse(
            response_type=ResponseType.ESCALATION,
            summary="I'm escalating your request to a support representative. You will receive a response within 48 hours.",
            actions=[
                Action(action=ActionType.ESCALATE_TO_HUMAN, details="Request escalated to human reviewer")
            ],
            conversation_id=conversation_id
        )
    
    def _handle_general_query(self, message: str, user_id: str, conversation_id: str) -> BotResponse:
        """Handle general queries using AI or helpful summary"""
        # Try AI generation first
        ai_response = self._generate_ai_response(message, [], "")
        if ai_response:
            return BotResponse(
                response_type=ResponseType.ANSWER,
                summary=ai_response,
                actions=[],
                conversation_id=conversation_id
            )
        
        return BotResponse(
            response_type=ResponseType.ANSWER,
            summary="I'm here to help with questions about internships, resume evaluation, roadmap generation, or disputing test results. How can I help you today?",
            actions=[],
            conversation_id=conversation_id
        )
    
    def _generate_summary_from_evidence(self, message: str, evidence: List[Evidence]) -> str:
        """Generate a summary response from evidence"""
        if not evidence:
            return "I don't have specific information about that topic."
        
        summary_parts = []
        for ev in evidence[:2]:
            summary_parts.append(f"Based on {ev.doc_title}: {ev.snippet}")
        
        return " ".join(summary_parts)
    
    def _create_error_response(self, error_message: str, conversation_id: str) -> BotResponse:
        """Create an error response"""
        return BotResponse(
            response_type=ResponseType.ANSWER,
            summary=f"I encountered an error processing your request: {error_message}. Please try again or contact support.",
            actions=[Action(action=ActionType.ESCALATE_TO_HUMAN, details="Technical error occurred")],
            conversation_id=conversation_id
        )
    
    def _log_audit(self, user_id: str, action: str, resource_type: str, resource_id: str, details: Dict[str, Any]):
        """Log audit trail"""
        audit_entry = {
            "id": str(uuid.uuid4()),
            "timestamp": datetime.utcnow().isoformat(),
            "user_id": user_id,
            "action": action,
            "resource_type": resource_type,
            "resource_id": resource_id,
            "details": details
        }
        self.audit_logs.append(audit_entry)
    
    def get_conversation_history(self, conversation_id: str) -> List[ConversationMessage]:
        """Get conversation history"""
        return self.conversations.get(conversation_id, [])
    
    def get_dispute_ticket(self, ticket_id: str) -> Optional[DisputeTicket]:
        """Get dispute ticket by ID"""
        return self.dispute_tickets.get(ticket_id)
    
    def get_candidate_profile(self, user_id: str) -> Optional[CandidateProfile]:
        """Get candidate profile"""
        return self.candidate_profiles.get(user_id)
    
    def create_candidate_profile(self, user_id: str, resume_data: Dict[str, Any]) -> CandidateProfile:
        """Create a new candidate profile"""
        profile = CandidateProfile(
            user_id=user_id,
            resume_data=resume_data,
            consent_level="basic"
        )
        self.candidate_profiles[user_id] = profile
        return profile

# Global bot service instance
bot_service = BotService()

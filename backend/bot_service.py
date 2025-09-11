#!/usr/bin/env python3
"""
Core bot service for handling conversations, disputes, and responses
"""

import json
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import uuid

from bot_models import (
    BotResponse, ConversationMessage, DisputeTicket, CandidateProfile,
    ResponseType, ReasonType, MetricType, ActionType, DisputeType,
    PriorityLevel, Evidence, Reason, Action, Provenance
)
from rag_system import rag_system

class BotService:
    def __init__(self):
        self.conversations: Dict[str, List[ConversationMessage]] = {}
        self.dispute_tickets: Dict[str, DisputeTicket] = {}
        self.candidate_profiles: Dict[str, CandidateProfile] = {}
        self.audit_logs: List[Dict[str, Any]] = []
        
        # Simple flag for sequential answers
        self.question_flag = 0  # 0 = first question, 1 = second question
        
        # Initialize RAG system
        rag_system.load_documents()
        
        logging.info("✅ Bot service initialized")
    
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
            if intent == "question":
                response = self._handle_question(message, user_id, conversation_id)
            elif intent == "dispute":
                response = self._handle_dispute_request(message, user_id, conversation_id)
            elif intent == "escalation":
                response = self._handle_escalation_request(message, user_id, conversation_id)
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
        """Analyze message intent using keyword matching and RAG"""
        message_lower = message.lower()
        
        # Debug logging
        logging.info(f"🔍 Analyzing intent for: '{message_lower}'")
        
        # Check for dispute keywords
        dispute_keywords = ["dispute", "appeal", "wrong", "incorrect", "mistake", "error", "unfair"]
        if any(keyword in message_lower for keyword in dispute_keywords):
            logging.info("✅ Intent: dispute")
            return "dispute"
        
        # Check for escalation keywords
        escalation_keywords = ["human", "manager", "supervisor", "escalate", "speak to someone"]
        if any(keyword in message_lower for keyword in escalation_keywords):
            logging.info("✅ Intent: escalation")
            return "escalation"
        
        # Check for question patterns (expanded to include more patterns)
        question_patterns = [
            "what", "how", "why", "when", "where", "?", "explain", "tell me",
            "i want to", "i need to", "i am not", "not allocated", "how do i",
            "apply for", "internship", "application", "help me", "can you"
        ]
        if any(pattern in message_lower for pattern in question_patterns):
            logging.info("✅ Intent: question")
            return "question"
        
        logging.info("✅ Intent: general")
        return "general"
    
    def _handle_question(self, message: str, user_id: str, conversation_id: str) -> BotResponse:
        """Handle questions using hardcoded answers with fuzzy matching"""
        try:
            # Check for hardcoded answers first
            hardcoded_response = self._check_hardcoded_answers(message, conversation_id)
            if hardcoded_response:
                return hardcoded_response
            
            # Fallback to RAG system for other questions
            evidence = rag_system.get_evidence(message, max_evidence=3)
            provenance = rag_system.get_provenance(message)
            
            if not evidence:
                return BotResponse(
                    response_type=ResponseType.ANSWER,
                    summary="I don't have specific information about that topic. Could you please rephrase your question or provide more details?",
                    actions=[Action(action=ActionType.REQUEST_MORE_INFO, details="Please provide more specific details about your question.")],
                    provenance=provenance,
                    conversation_id=conversation_id
                )
            
            # Generate response from evidence
            summary = self._generate_summary_from_evidence(message, evidence)
            
            return BotResponse(
                response_type=ResponseType.ANSWER,
                summary=summary,
                reasons=[],  # No specific reasons for general questions
                actions=[],
                provenance=provenance,
                conversation_id=conversation_id
            )
            
        except Exception as e:
            logging.error(f"❌ Error handling question: {e}")
            return self._create_error_response(str(e), conversation_id)
    
    def _handle_dispute_request(self, message: str, user_id: str, conversation_id: str) -> BotResponse:
        """Handle dispute requests"""
        try:
            # Check if user has recent test results or applications
            candidate_profile = self.candidate_profiles.get(user_id)
            
            if not candidate_profile:
                return BotResponse(
                    response_type=ResponseType.ANSWER,
                    summary="I don't have your application or test data on file. Please provide your candidate ID or application details to proceed with a dispute.",
                    actions=[Action(action=ActionType.REQUEST_MORE_INFO, details="Please provide your candidate ID or application reference number.")],
                    conversation_id=conversation_id
                )
            
            # Create dispute ticket
            dispute_ticket = DisputeTicket(
                user_id=user_id,
                conversation_id=conversation_id,
                dispute_type=DisputeType.OTHER,  # Default, can be refined
                description=message,
                priority=PriorityLevel.MEDIUM
            )
            
            self.dispute_tickets[dispute_ticket.id] = dispute_ticket
            
            return BotResponse(
                response_type=ResponseType.DISPUTE_TICKET,
                summary=f"I've created a dispute ticket (#{dispute_ticket.id[:8]}) for your concern. A human reviewer will respond within 48 hours.",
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
            summary="I'm escalating your request to a human reviewer. You should receive a response within 48 hours.",
            actions=[
                Action(action=ActionType.ESCALATE_TO_HUMAN, details="Request escalated to human reviewer")
            ],
            conversation_id=conversation_id
        )
    
    def _handle_general_query(self, message: str, user_id: str, conversation_id: str) -> BotResponse:
        """Handle general queries"""
        return BotResponse(
            response_type=ResponseType.ANSWER,
            summary="I'm here to help with questions about your application, test results, or to assist with disputes. How can I help you today?",
            actions=[],
            conversation_id=conversation_id
        )
    
    def _check_hardcoded_answers(self, message: str, conversation_id: str) -> Optional[BotResponse]:
        """Simple sequential hardcoded answers using flag"""
        message_lower = message.lower().strip()
        
        # Debug logging
        logging.info(f"🔍 Checking hardcoded answers for: '{message_lower}'")
        logging.info(f"🔍 Current question flag: {self.question_flag}")
        
        # Simple approach: Check if message contains internship-related keywords
        internship_keywords = ["internship", "apply", "application", "allocated", "not", "skills", "required"]
        has_internship_keywords = any(keyword in message_lower for keyword in internship_keywords)
        
        if has_internship_keywords:
            if self.question_flag == 0:
                # First question - give first answer
                logging.info("✅ First question detected - returning first answer")
                self.question_flag = 1  # Set flag to 1 for next question
                return BotResponse(
                    response_type=ResponseType.ANSWER,
                    summary="Go to the government department, section Select the organization you are interested in, upload your resume, and, if required, complete the optional assessment test. Based on your profile and submissions, a roadmap will be provided to highlight any areas for improvement that align with the company's requirements.",
                    reasons=[],
                    actions=[],
                    provenance=[],
                    conversation_id=conversation_id
                )
            else:
                # Second question - give second answer
                logging.info("✅ Second question detected - returning second answer")
                self.question_flag = 0  # Reset flag to 0 for next cycle
                return BotResponse(
                    response_type=ResponseType.ANSWER,
                    summary="Securing an internship can be a competitive process. Apply in the dispute portal for human review.",
                    reasons=[],
                    actions=[],
                    provenance=[],
                    conversation_id=conversation_id
                )
        
        return None
    
    def _generate_summary_from_evidence(self, message: str, evidence: List[Evidence]) -> str:
        """Generate a summary response from evidence"""
        if not evidence:
            return "I don't have specific information about that topic."
        
        # Simple summarization - in production, use a proper LLM
        summary_parts = []
        for i, ev in enumerate(evidence[:2]):  # Use top 2 pieces of evidence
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

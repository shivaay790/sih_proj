#!/usr/bin/env python3
"""
Enhanced dispute management system with structured workflow
"""

import json
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import uuid

from bot_models import DisputeTicket, PriorityLevel, DisputeType, AuditLog

class DisputeManager:
    def __init__(self):
        self.tickets: Dict[str, DisputeTicket] = {}
        self.audit_logs: List[AuditLog] = []
        self.sla_config = {
            PriorityLevel.LOW: timedelta(hours=72),      # 3 days
            PriorityLevel.MEDIUM: timedelta(hours=48),   # 2 days
            PriorityLevel.HIGH: timedelta(hours=24),     # 1 day
            PriorityLevel.URGENT: timedelta(hours=8)     # 8 hours
        }
        
        logging.info("✅ Dispute manager initialized")
    
    def create_dispute_ticket(self, user_id: str, dispute_type: str, description: str, 
                            evidence: List[Dict[str, Any]] = None, 
                            conversation_id: str = None) -> DisputeTicket:
        """Create a new dispute ticket with automatic priority assignment"""
        try:
            # Determine priority based on dispute type and content
            priority = self._determine_priority(dispute_type, description)
            
            # Create ticket
            ticket = DisputeTicket(
                user_id=user_id,
                conversation_id=conversation_id or "new",
                dispute_type=DisputeType(dispute_type),
                description=description,
                evidence=evidence or [],
                priority=priority,
                sla_deadline=self._calculate_sla_deadline(priority)
            )
            
            self.tickets[ticket.id] = ticket
            
            # Log audit trail
            self._log_audit(
                user_id=user_id,
                action="dispute_created",
                resource_type="dispute_ticket",
                resource_id=ticket.id,
                details={
                    "dispute_type": dispute_type,
                    "priority": priority.value,
                    "sla_deadline": ticket.sla_deadline
                }
            )
            
            logging.info(f"✅ Created dispute ticket {ticket.id} for user {user_id}")
            return ticket
            
        except Exception as e:
            logging.error(f"❌ Error creating dispute ticket: {e}")
            raise
    
    def _determine_priority(self, dispute_type: str, description: str) -> PriorityLevel:
        """Determine priority based on dispute type and content analysis"""
        description_lower = description.lower()
        
        # High priority keywords
        high_priority_keywords = [
            "urgent", "emergency", "immediate", "critical", "fraud", "cheating",
            "security", "breach", "hack", "unauthorized", "discrimination"
        ]
        
        # Check for high priority keywords
        if any(keyword in description_lower for keyword in high_priority_keywords):
            return PriorityLevel.HIGH
        
        # Check dispute type
        if dispute_type in ["misconduct", "technical_issue"]:
            return PriorityLevel.HIGH
        elif dispute_type == "scoring":
            return PriorityLevel.MEDIUM
        else:
            return PriorityLevel.LOW
    
    def _calculate_sla_deadline(self, priority: PriorityLevel) -> str:
        """Calculate SLA deadline based on priority"""
        deadline = datetime.utcnow() + self.sla_config[priority]
        return deadline.isoformat()
    
    def assign_ticket(self, ticket_id: str, reviewer_id: str) -> bool:
        """Assign ticket to a human reviewer"""
        try:
            if ticket_id not in self.tickets:
                return False
            
            ticket = self.tickets[ticket_id]
            ticket.assigned_to = reviewer_id
            ticket.status = "in_review"
            
            # Log assignment
            self._log_audit(
                user_id=reviewer_id,
                action="ticket_assigned",
                resource_type="dispute_ticket",
                resource_id=ticket_id,
                details={"assigned_to": reviewer_id}
            )
            
            logging.info(f"✅ Assigned ticket {ticket_id} to reviewer {reviewer_id}")
            return True
            
        except Exception as e:
            logging.error(f"❌ Error assigning ticket: {e}")
            return False
    
    def resolve_ticket(self, ticket_id: str, resolution: str, reviewer_id: str) -> bool:
        """Resolve a dispute ticket"""
        try:
            if ticket_id not in self.tickets:
                return False
            
            ticket = self.tickets[ticket_id]
            ticket.status = "resolved"
            ticket.resolution = resolution
            ticket.human_reviewer_id = reviewer_id
            
            # Log resolution
            self._log_audit(
                user_id=reviewer_id,
                action="ticket_resolved",
                resource_type="dispute_ticket",
                resource_id=ticket_id,
                details={"resolution": resolution}
            )
            
            logging.info(f"✅ Resolved ticket {ticket_id} by reviewer {reviewer_id}")
            return True
            
        except Exception as e:
            logging.error(f"❌ Error resolving ticket: {e}")
            return False
    
    def get_ticket_status(self, ticket_id: str) -> Optional[Dict[str, Any]]:
        """Get ticket status and SLA information"""
        if ticket_id not in self.tickets:
            return None
        
        ticket = self.tickets[ticket_id]
        now = datetime.utcnow()
        deadline = datetime.fromisoformat(ticket.sla_deadline)
        
        return {
            "ticket_id": ticket.id,
            "status": ticket.status,
            "priority": ticket.priority.value,
            "created_at": ticket.created_at,
            "sla_deadline": ticket.sla_deadline,
            "assigned_to": ticket.assigned_to,
            "is_overdue": now > deadline,
            "time_remaining": str(deadline - now) if deadline > now else "Overdue"
        }
    
    def get_user_tickets(self, user_id: str) -> List[Dict[str, Any]]:
        """Get all tickets for a user"""
        user_tickets = []
        for ticket in self.tickets.values():
            if ticket.user_id == user_id:
                status_info = self.get_ticket_status(ticket.id)
                user_tickets.append(status_info)
        
        return sorted(user_tickets, key=lambda x: x["created_at"], reverse=True)
    
    def get_overdue_tickets(self) -> List[Dict[str, Any]]:
        """Get all overdue tickets"""
        overdue_tickets = []
        for ticket in self.tickets.values():
            if ticket.status in ["open", "in_review"]:
                status_info = self.get_ticket_status(ticket.id)
                if status_info["is_overdue"]:
                    overdue_tickets.append(status_info)
        
        return overdue_tickets
    
    def escalate_ticket(self, ticket_id: str, reason: str, escalated_by: str) -> bool:
        """Escalate a ticket to higher priority"""
        try:
            if ticket_id not in self.tickets:
                return False
            
            ticket = self.tickets[ticket_id]
            
            # Increase priority
            if ticket.priority == PriorityLevel.LOW:
                ticket.priority = PriorityLevel.MEDIUM
            elif ticket.priority == PriorityLevel.MEDIUM:
                ticket.priority = PriorityLevel.HIGH
            elif ticket.priority == PriorityLevel.HIGH:
                ticket.priority = PriorityLevel.URGENT
            
            # Update SLA deadline
            ticket.sla_deadline = self._calculate_sla_deadline(ticket.priority)
            
            # Log escalation
            self._log_audit(
                user_id=escalated_by,
                action="ticket_escalated",
                resource_type="dispute_ticket",
                resource_id=ticket_id,
                details={
                    "new_priority": ticket.priority.value,
                    "reason": reason
                }
            )
            
            logging.info(f"✅ Escalated ticket {ticket_id} to {ticket.priority.value}")
            return True
            
        except Exception as e:
            logging.error(f"❌ Error escalating ticket: {e}")
            return False
    
    def _log_audit(self, user_id: str, action: str, resource_type: str, 
                   resource_id: str, details: Dict[str, Any]):
        """Log audit trail"""
        audit_entry = AuditLog(
            user_id=user_id,
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            details=details
        )
        self.audit_logs.append(audit_entry)
    
    def get_audit_logs(self, user_id: str = None, resource_id: str = None) -> List[Dict[str, Any]]:
        """Get audit logs with optional filtering"""
        logs = []
        for log in self.audit_logs:
            if user_id and log.user_id != user_id:
                continue
            if resource_id and log.resource_id != resource_id:
                continue
            
            logs.append({
                "id": log.id,
                "timestamp": log.timestamp,
                "user_id": log.user_id,
                "action": log.action,
                "resource_type": log.resource_type,
                "resource_id": log.resource_id,
                "details": log.details
            })
        
        return sorted(logs, key=lambda x: x["timestamp"], reverse=True)
    
    def generate_dispute_report(self, ticket_id: str) -> Dict[str, Any]:
        """Generate comprehensive dispute report"""
        if ticket_id not in self.tickets:
            return None
        
        ticket = self.tickets[ticket_id]
        audit_logs = self.get_audit_logs(resource_id=ticket_id)
        status_info = self.get_ticket_status(ticket_id)
        
        return {
            "ticket": {
                "id": ticket.id,
                "user_id": ticket.user_id,
                "dispute_type": ticket.dispute_type.value,
                "description": ticket.description,
                "evidence": ticket.evidence,
                "status": ticket.status,
                "priority": ticket.priority.value,
                "created_at": ticket.created_at,
                "assigned_to": ticket.assigned_to,
                "resolution": ticket.resolution,
                "human_reviewer_id": ticket.human_reviewer_id
            },
            "status_info": status_info,
            "audit_trail": audit_logs,
            "sla_compliance": not status_info["is_overdue"] if status_info else True
        }

# Global dispute manager instance
dispute_manager = DisputeManager()

from database import db
from datetime import datetime
import uuid


def create_ticket(ticket_type, price=0):
    """Create a new ticket with unique ID"""
    ticket_id = "T-" + str(uuid.uuid4())[:6].upper()
    db.create_ticket(ticket_id, ticket_type, price)
    return ticket_id


def validate_entry(ticket_id):
    """Validate a ticket for museum entry"""
    return db.validate_entry(ticket_id)


def validate_exit(ticket_id):
    """Validate a ticket for museum exit"""
    return db.validate_exit(ticket_id)


def get_dashboard():
    """Get current visitor count inside museum"""
    return db.get_visitors_inside()


def get_dashboard_stats():
    """Get complete dashboard statistics"""
    return db.get_dashboard_stats()


def get_recent_activity(limit=10):
    """Get recent activity logs"""
    return db.get_recent_activity(limit)


def log_ticket_sale(ticket_type, price, quantity=1):
    """Log a ticket sale transaction"""
    db.log_transaction("SALE", price * quantity, {
        "ticket_type": ticket_type,
        "quantity": quantity
    })

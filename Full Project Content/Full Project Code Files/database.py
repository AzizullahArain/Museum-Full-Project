from pymongo import MongoClient
from datetime import datetime


class Database:
    def __init__(self):
        self.client = MongoClient("mongodb://localhost:27017/")
        self.db = self.client["museum_system"]

        # Collections
        self.users = self.db["users"]
        self.tickets = self.db["tickets"]
        self.transactions = self.db["transactions"]
        self.logs = self.db["logs"]
        self.settings = self.db["settings"]

    # ===== USER METHODS =====
    def register_user(self, name, email, password):
        """Register a new user"""
        if self.users.find_one({"email": email}):
            return False

        user = {
            "name": name,
            "email": email,
            "password": password,
            "created_at": datetime.now(),
            "role": "user"
        }

        self.users.insert_one(user)
        return True

    def login_user(self, email, password):
        """Authenticate user"""
        user = self.users.find_one({
            "email": email,
            "password": password
        })

        if user:
            # Update last login
            self.users.update_one(
                {"email": email},
                {"$set": {"last_login": datetime.now()}}
            )
            return user
        return None

    def reset_password(self, email, new_password):
        """Reset user password"""
        result = self.users.update_one(
            {"email": email},
            {"$set": {"password": new_password, "updated_at": datetime.now()}}
        )
        return result.modified_count > 0

    # ===== TICKET METHODS =====
    def create_ticket(self, ticket_id, ticket_type, price=0):
        """Create a new ticket"""
        ticket = {
            "ticket_id": ticket_id,
            "type": ticket_type,
            "price": price,
            "is_used": False,
            "entry": {"time": None, "by": None},
            "exit": {"time": None, "by": None},
            "created_at": datetime.now()
        }

        self.tickets.insert_one(ticket)
        return ticket_id

    def get_ticket(self, ticket_id):
        """Get ticket by ID"""
        return self.tickets.find_one({"ticket_id": ticket_id})

    def validate_entry(self, ticket_id):
        """Validate ticket for entry"""
        ticket = self.tickets.find_one({"ticket_id": ticket_id})

        if not ticket:
            return "INVALID"

        if ticket["is_used"]:
            return "USED"

        self.tickets.update_one(
            {"ticket_id": ticket_id},
            {
                "$set": {
                    "is_used": True,
                    "entry.time": datetime.now(),
                    "entry.by": ticket.get("type", "Unknown")
                }
            }
        )

        # Log the entry
        self.log_action("ENTRY", ticket_id)

        return "ALLOWED"

    def validate_exit(self, ticket_id):
        """Validate ticket for exit"""
        ticket = self.tickets.find_one({"ticket_id": ticket_id})

        if not ticket:
            return "INVALID"

        self.tickets.update_one(
            {"ticket_id": ticket_id},
            {"$set": {"exit.time": datetime.now()}}
        )

        # Log the exit
        self.log_action("EXIT", ticket_id)

        return "EXIT OK"

    def get_visitors_inside(self):
        """Get count of visitors currently inside"""
        return self.tickets.count_documents({
            "is_used": True,
            "exit.time": None
        })

    def get_dashboard_stats(self):
        """Get dashboard statistics"""
        total_visitors = self.tickets.count_documents({})
        tickets_sold = self.tickets.count_documents({"is_used": True})
        currently_inside = self.get_visitors_inside()

        # Calculate revenue
        total_revenue = 0
        for ticket in self.tickets.find({"price": {"$exists": True}}):
            total_revenue += ticket.get("price", 0)

        return {
            "total_visitors": total_visitors,
            "tickets_sold": tickets_sold,
            "currently_inside": currently_inside,
            "revenue": total_revenue
        }

    # ===== TRANSACTION METHODS =====
    def log_transaction(self, transaction_type, amount, details=None):
        """Log a transaction"""
        transaction = {
            "type": transaction_type,
            "amount": amount,
            "details": details or {},
            "timestamp": datetime.now()
        }
        self.transactions.insert_one(transaction)

    # ===== LOG METHODS =====
    def log_action(self, action_type, ticket_id=None, details=None):
        """Log an action"""
        log = {
            "action": action_type,
            "ticket_id": ticket_id,
            "details": details or {},
            "timestamp": datetime.now()
        }
        self.logs.insert_one(log)

    def get_recent_activity(self, limit=10):
        """Get recent activity logs"""
        return list(self.logs.find().sort("timestamp", -1).limit(limit))


# Global instance
db = Database()
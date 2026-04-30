"""
User Session Management for Museum Ticketing System
"""

from datetime import datetime, timedelta


class SessionManager:
    """Manages user sessions with login/logout functionality"""

    def __init__(self):
        self.current_user = None
        self.session_start = None
        self.session_duration = timedelta(hours=8)  # 8 hour sessions

    def login(self, user_data):
        """Store user session data"""
        self.current_user = {
            "id": str(user_data.get("_id", "")),
            "name": user_data.get("name", ""),
            "email": user_data.get("email", ""),
            "role": user_data.get("role", "user"),
        }
        self.session_start = datetime.now()
        return True

    def logout(self):
        """Clear user session"""
        self.current_user = None
        self.session_start = None
        return True

    def is_logged_in(self):
        """Check if user has active session"""
        if not self.current_user:
            return False

        # Check session expiry
        if self.session_start:
            elapsed = datetime.now() - self.session_start
            if elapsed > self.session_duration:
                self.logout()
                return False

        return True

    def get_user(self):
        """Get current user data"""
        return self.current_user

    def get_user_name(self):
        """Get current user's display name"""
        if self.current_user:
            return self.current_user.get("name", "User")
        return "Guest"


# Global session instance
session = SessionManager()

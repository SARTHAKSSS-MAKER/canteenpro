from flask_login import UserMixin
from app import db, login_manager  # Import login_manager

class User(UserMixin):
    def __init__(self, id, email, password):
        self.id = id
        self.email = email
        self.password = password

# Load user function for Flask-Login
@login_manager.user_loader
def load_user(user_id):
    cursor = db.cursor()
    cursor.execute("SELECT id, email, password FROM users WHERE id = %s", (user_id,))
    user = cursor.fetchone()
    cursor.close()

    if user:
        return User(user[0], user[1], user[2])  # Returning User object with ID, email, and password
    return None
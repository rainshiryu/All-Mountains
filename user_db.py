import sqlite3
import json
from werkzeug.security import generate_password_hash, check_password_hash

DB_FILE = "all_mountains_users.db"

def get_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Creates the users table if it doesn't already exist."""
    with get_connection() as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS users (
                username TEXT PRIMARY KEY,
                password_hash TEXT NOT NULL,
                profile TEXT DEFAULT '{}'
            )
        ''')
        conn.commit()

def authenticate_or_register(username, password):
    """
    Logs in an existing user or registers a new one if the username doesn't exist.
    Returns (True, None) on success, or (False, error_message) on failure.
    """
    with get_connection() as conn:
        cursor = conn.execute(
            "SELECT password_hash FROM users WHERE username = ?", 
            (username,)
        )
        row = cursor.fetchone()

        if row is None:
            # Register new user with a hashed password
            hashed_pw = generate_password_hash(password)
            conn.execute(
                "INSERT INTO users (username, password_hash, profile) VALUES (?, ?, ?)",
                (username, hashed_pw, json.dumps({}))
            )
            conn.commit()
            return True, None
        else:
            # Verify existing user's password
            if check_password_hash(row["password_hash"], password):
                return True, None
            else:
                return False, "Incorrect password. Please try again."

def get_user_profile(username):
    """Retrieves a user's saved profile dictionary (useful for Mountain_Information)."""
    with get_connection() as conn:
        row = conn.execute(
            "SELECT profile FROM users WHERE username = ?", 
            (username,)
        ).fetchone()
        return json.loads(row["profile"]) if row else {}

def update_user_profile(username, profile_data):
    """Updates a user's profile dictionary in the database."""
    with get_connection() as conn:
        conn.execute(
            "UPDATE users SET profile = ? WHERE username = ?",
            (json.dumps(profile_data), username)
        )
        conn.commit()
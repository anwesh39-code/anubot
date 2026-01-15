import sqlite3

conn = sqlite3.connect("users.db", check_same_thread=False)
db = conn.cursor()

# USERS TABLE
db.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    balance INTEGER DEFAULT 0,
    referred_by INTEGER
)
""")

# WITHDRAW REQUESTS
db.execute("""
CREATE TABLE IF NOT EXISTS withdraw_requests (
    user_id INTEGER PRIMARY KEY,
    amount INTEGER
)
""")

# WITHDRAW HISTORY
db.execute("""
CREATE TABLE IF NOT EXISTS withdraw_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    amount INTEGER,
    status TEXT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
)
""")

conn.commit()

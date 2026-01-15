# admin_config.py
import bcrypt

# -------- ADMIN LOGIN --------
ADMIN_USERNAME = "admin"

# default password: admin123
# (you can change it later from dashboard)
ADMIN_PASSWORD_HASH = bcrypt.hashpw(
    b"admin123",
    bcrypt.gensalt()
)

# -------- DASHBOARD → BOT API KEY --------
# admin_config.py
ADMIN_API_KEY = "TEST_SECRET_123"


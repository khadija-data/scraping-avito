import os
import urllib.parse
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

# Load .env file
load_dotenv()

# Read env variables safely
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME")

# Validate critical variables
if not all([DB_USER, DB_PASSWORD, DB_NAME]):
    raise ValueError("❌ Missing database credentials in .env file")

# Encode password (important if special chars exist)
DB_PASSWORD = urllib.parse.quote_plus(DB_PASSWORD)

# Create connection string
DATABASE_URL = (
    f"postgresql+psycopg://{DB_USER}:{DB_PASSWORD}@"
    f"{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

engine = create_engine(DATABASE_URL, echo=False)

# Test connection
with engine.connect() as conn:
    print("✅ Connected successfully!")

    # Load SQL file
    with open("warehouse/creation.sql", "r", encoding="utf-8") as file:
        sql_script = file.read()

    # Execute SQL statements safely
    statements = [s.strip() for s in sql_script.split(";") if s.strip()]

    try:
        for stmt in statements:
            conn.execute(text(stmt))

        conn.commit()
        print("✅ Tables created successfully!")

    except Exception as e:
        conn.rollback()
        print("❌ ERROR while executing SQL:", e)
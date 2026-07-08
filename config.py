"""Loads app configuration from environment variables / .env."""
import os

from dotenv import load_dotenv

load_dotenv()

SUPABASE_URL: str = os.environ["SUPABASE_URL"]
SUPABASE_ANON_KEY: str = os.environ["SUPABASE_ANON_KEY"]
ANTHROPIC_API_KEY: str = os.environ.get("ANTHROPIC_API_KEY", "")

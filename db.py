"""Supabase client factory. Uses the anon key only — RLS enforces per-user access."""
from supabase import Client, create_client

from config import SUPABASE_ANON_KEY, SUPABASE_URL


def get_client() -> Client:
    return create_client(SUPABASE_URL, SUPABASE_ANON_KEY)

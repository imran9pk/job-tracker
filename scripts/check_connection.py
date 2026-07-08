"""Confirms Supabase is reachable and the applications table exists.

Run with no auth session, so RLS will return zero rows even if data exists —
this only checks connectivity and schema, not row access.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from db import get_client  # noqa: E402


def main() -> None:
    try:
        client = get_client()
        result = client.table("applications").select("id").limit(1).execute()
    except Exception as exc:
        print(f"Connection failed: {exc}")
        print("If the Supabase project has been idle 7+ days, it may be paused — "
              "check the Supabase dashboard and unpause it.")
        sys.exit(1)

    print("Connected. 'applications' table is reachable.")
    print(f"Rows visible to anon/no-auth session: {len(result.data)}")


if __name__ == "__main__":
    main()

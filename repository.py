"""CRUD against the `applications` table. Callers must pass an authenticated
client (see auth.get_authenticated_client) so RLS scopes rows to the caller.
"""
from typing import Any

from supabase import Client

TABLE = "applications"


def list_applications(client: Client) -> list[dict[str, Any]]:
    result = client.table(TABLE).select("*").order("date_added", desc=True).execute()
    return result.data


def insert_application(client: Client, user_id: str, payload: dict[str, Any]) -> dict[str, Any]:
    result = client.table(TABLE).insert({**payload, "user_id": user_id, "source": "Manual"}).execute()
    return result.data[0]


def update_application(client: Client, app_id: str, payload: dict[str, Any]) -> dict[str, Any]:
    result = client.table(TABLE).update(payload).eq("id", app_id).execute()
    return result.data[0]


def delete_application(client: Client, app_id: str) -> None:
    client.table(TABLE).delete().eq("id", app_id).execute()

from typing import Any

import pandas as pd
import streamlit as st

from auth import get_authenticated_client, sign_out
from models import STATUS_OPTIONS, Application
from repository import delete_application, list_applications
from ui.form import render_application_dialog

DISPLAY_COLUMNS = [
    "university_name",
    "city_country",
    "application_status",
    "deadline",
    "submission_date",
    "result_date",
    "decision",
    "job_posting_link",
    "source",
]

COLUMN_CONFIG = {
    "university_name": st.column_config.TextColumn("University / Company", width="medium"),
    "city_country": st.column_config.TextColumn("City, Country"),
    "application_status": st.column_config.TextColumn("Status"),
    "deadline": st.column_config.DateColumn("Deadline", format="YYYY-MM-DD"),
    "submission_date": st.column_config.DateColumn("Submitted", format="YYYY-MM-DD"),
    "result_date": st.column_config.DateColumn("Result", format="YYYY-MM-DD"),
    "decision": st.column_config.TextColumn("Decision"),
    "job_posting_link": st.column_config.LinkColumn("Posting", display_text="Open"),
    "source": st.column_config.TextColumn("Source"),
}


def render_applications_page() -> None:
    st.title("Applications")

    rows = _load_rows()
    if rows is None:
        return

    filtered = _apply_filters(rows)

    top_left, top_right = st.columns([1, 1])
    if top_left.button("+ Add application", type="primary"):
        render_application_dialog(Application.blank())
    if rows and top_right.download_button(
        "Export CSV",
        pd.DataFrame(rows).to_csv(index=False),
        file_name="applications_backup.csv",
        mime="text/csv",
        use_container_width=False,
    ):
        pass

    if not rows:
        st.info("No applications yet. Click **+ Add application** to create the first one.")
        return
    if not filtered:
        st.info("No applications match the current filters.")
        return

    df = pd.DataFrame(filtered)
    for col in DISPLAY_COLUMNS:
        if col not in df.columns:
            df[col] = None

    event = st.dataframe(
        df,
        column_order=DISPLAY_COLUMNS,
        column_config=COLUMN_CONFIG,
        hide_index=True,
        use_container_width=True,
        on_select="rerun",
        selection_mode="single-row",
        key="applications_table",
    )

    selected_positions = event.selection.rows if event and event.selection else []
    if selected_positions:
        selected_row = filtered[selected_positions[0]]
        col_edit, col_delete = st.columns([1, 1])
        if col_edit.button("Edit selected", use_container_width=True):
            render_application_dialog(Application.from_row(selected_row))
        if col_delete.button("Delete selected", use_container_width=True):
            _confirm_delete(selected_row["id"], selected_row.get("university_name") or "(unnamed)")


def _load_rows() -> list[dict[str, Any]] | None:
    try:
        client = get_authenticated_client()
        return list_applications(client)
    except Exception as exc:
        message = str(exc)
        if "JWT" in message or "401" in message:
            st.warning("Your session expired. Please log in again.")
            sign_out()
            st.rerun()
        st.error(
            "Could not reach the database. If this Supabase project has been idle "
            "for 7+ days it may be paused — check the Supabase dashboard.\n\n"
            f"Details: {message}"
        )
        return None


def _apply_filters(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    with st.sidebar:
        st.markdown(f"Logged in as **{st.session_state.get('user_email', '')}**")
        if st.button("Log out", use_container_width=True):
            sign_out()
            st.rerun()

        st.markdown("### Filters")
        status_filter = st.multiselect("Status", STATUS_OPTIONS, default=STATUS_OPTIONS)
        country_filter = st.text_input("City / Country contains")
        deadline_range = st.date_input("Deadline range", value=())

    filtered = [r for r in rows if r.get("application_status") in status_filter]

    if country_filter:
        needle = country_filter.strip().lower()
        filtered = [r for r in filtered if needle in (r.get("city_country") or "").lower()]

    if isinstance(deadline_range, tuple) and len(deadline_range) == 2:
        start, end = deadline_range
        filtered = [
            r
            for r in filtered
            if r.get("deadline") and start.isoformat() <= r["deadline"] <= end.isoformat()
        ]

    return filtered


@st.dialog("Confirm delete")
def _confirm_delete(app_id: str, name: str) -> None:
    st.warning(f"Delete the application for **{name}**? This can't be undone.")
    col_confirm, col_cancel = st.columns(2)
    if col_confirm.button("Delete", type="primary", use_container_width=True):
        client = get_authenticated_client()
        delete_application(client, app_id)
        st.toast("Deleted.")
        st.rerun()
    if col_cancel.button("Cancel", use_container_width=True):
        st.rerun()

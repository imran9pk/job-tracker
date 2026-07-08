import streamlit as st

from auth import get_authenticated_client
from models import STATUS_OPTIONS, Application
from repository import insert_application, update_application


@st.dialog("Application", width="large")
def render_application_dialog(application: Application) -> None:
    is_edit = application.id is not None

    university_name = st.text_input("University / Company", value=application.university_name)
    job_posting_link = st.text_input("Job posting link", value=application.job_posting_link)
    application_portal_link = st.text_input(
        "Application portal link", value=application.application_portal_link
    )
    city_country = st.text_input("City, Country", value=application.city_country)

    col1, col2 = st.columns(2)
    username = col1.text_input("Portal username", value=application.username)
    password = col2.text_input("Portal password", value=application.password)

    application_status = st.selectbox(
        "Status", STATUS_OPTIONS, index=STATUS_OPTIONS.index(application.application_status)
    )

    col3, col4, col5 = st.columns(3)
    deadline = col3.date_input("Deadline", value=application.deadline, format="YYYY-MM-DD")
    submission_date = col4.date_input(
        "Submission date", value=application.submission_date, format="YYYY-MM-DD"
    )
    result_date = col5.date_input("Result date", value=application.result_date, format="YYYY-MM-DD")

    references_submitted = st.checkbox(
        "References submitted", value=application.references_submitted
    )
    decision = st.text_input("Decision", value=application.decision)
    comments = st.text_area("Comments", value=application.comments)

    if application.source and application.source != "Manual":
        st.caption(f"Source: {application.source}")

    col_save, col_cancel = st.columns(2)
    save_clicked = col_save.button("Save", type="primary", use_container_width=True)
    cancel_clicked = col_cancel.button("Cancel", use_container_width=True)

    if cancel_clicked:
        st.rerun()

    if save_clicked:
        if not university_name.strip():
            st.error("University / Company is required.")
            return

        application.university_name = university_name
        application.job_posting_link = job_posting_link
        application.application_portal_link = application_portal_link
        application.city_country = city_country
        application.username = username
        application.password = password
        application.application_status = application_status
        application.deadline = deadline
        application.submission_date = submission_date
        application.result_date = result_date
        application.references_submitted = references_submitted
        application.decision = decision
        application.comments = comments

        client = get_authenticated_client()
        if is_edit:
            update_application(client, application.id, application.to_payload())
            st.toast("Application updated.")
        else:
            insert_application(client, st.session_state.user_id, application.to_payload())
            st.toast("Application added.")
        st.rerun()

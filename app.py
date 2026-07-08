import streamlit as st

from auth import is_logged_in
from ui.login import render_login_form
from ui.table import render_applications_page

st.set_page_config(page_title="Job Application Tracker", page_icon="\U0001F4CB", layout="wide")


def main() -> None:
    if not is_logged_in():
        render_login_form()
        return

    render_applications_page()


if __name__ == "__main__":
    main()

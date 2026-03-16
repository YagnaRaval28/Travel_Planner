import streamlit as st


SESSION_DEFAULTS = {
    "trip_query": "",
    "trip_result": None,
    "trip_error": None,
}


def init_session_state() -> None:
    for key, value in SESSION_DEFAULTS.items():
        if key not in st.session_state:
            st.session_state[key] = value


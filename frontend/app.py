import streamlit as st

from frontend.components.header import render_header
from frontend.components.query_form import render_query_form
from frontend.components.results import render_results
from frontend.components.theme import render_light_theme
from frontend.config.ui import DEFAULT_QUERY, PAGE_CONFIG
from frontend.services.planner_service import generate_plan
from frontend.state.session import init_session_state


def run() -> None:
    st.set_page_config(**PAGE_CONFIG)
    render_light_theme()
    init_session_state()

    render_header()
    submitted, query = render_query_form(st.session_state.trip_query or DEFAULT_QUERY)

    if submitted:
        st.session_state.trip_query = query
        st.session_state.trip_error = None

        if not query:
            st.session_state.trip_result = None
            st.session_state.trip_error = "Please enter a trip request."
        else:
            with st.spinner("Planning your trip..."):
                try:
                    st.session_state.trip_result = generate_plan(query)
                except Exception as exc:
                    st.session_state.trip_result = None
                    st.session_state.trip_error = f"Error while generating trip plan: {exc}"

    if st.session_state.trip_error:
        st.error(st.session_state.trip_error)

    if st.session_state.trip_result:
        render_results(st.session_state.trip_result)


if __name__ == "__main__":
    run()

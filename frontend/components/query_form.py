import streamlit as st
from datetime import date, timedelta


def render_query_form(default_query: str) -> tuple[bool, str]:
    notes_prefill = default_query or ""
    marker = "\n\nSelected trip details:"
    if marker in notes_prefill:
        notes_prefill = notes_prefill.split(marker, 1)[0].strip()

    def build_enriched_query(
        notes: str,
        departure_city: str,
        arrival_city: str,
        travelers: int,
        outbound_date: date,
        return_date: date,
        budget_type: str,
    ) -> str:
        base = notes.strip()
        structured_details = (
            "Selected trip details: "
            f"Departure city: {departure_city}. "
            f"Arrival city: {arrival_city}. "
            f"Travelers: {travelers}. "
            f"Outbound date: {outbound_date.isoformat()}. "
            f"Return date: {return_date.isoformat()}. "
            f"Budget type: {budget_type}."
        )
        if base:
            return f"{base}\n\n{structured_details}"
        return (
            f"I want to travel from {departure_city} to {arrival_city} for {travelers} people "
            f"from {outbound_date.isoformat()} to {return_date.isoformat()} with a {budget_type} budget.\n\n"
            f"{structured_details}"
        )

    with st.form("trip_query_form"):
        st.markdown('<div class="tp-section-title">Trip Inputs</div>', unsafe_allow_html=True)
        st.markdown(
            '<div class="tp-subtle">Use the selectors for clean structured planning. '
            "Add extra preferences in notes.</div>",
            unsafe_allow_html=True,
        )
        city_col1, city_col2 = st.columns(2)
        with city_col1:
            departure_city = st.text_input("Departure City", value="Ahmedabad")
        with city_col2:
            arrival_city = st.text_input("Arrival City", value="Goa")

        choice_col1, choice_col2 = st.columns(2)
        with choice_col1:
            travelers = st.selectbox("Number of Travelers", options=[1, 2, 3, 4, 5, 6], index=0)
        with choice_col2:
            budget_type = st.selectbox(
                "Budget Type",
                options=["budget", "mid-range", "luxury"],
                index=1,
            )

        date_col1, date_col2 = st.columns(2)
        default_outbound = date.today() + timedelta(days=30)
        default_return = default_outbound + timedelta(days=5)
        with date_col1:
            outbound_date = st.date_input("Outbound Date", value=default_outbound)
        with date_col2:
            return_date = st.date_input("Return Date", value=default_return)

        notes = st.text_area(
            "Additional Trip Notes (Optional)",
            value=notes_prefill,
            height=100,
            placeholder="Add preferences like hotel area, airlines, or activities.",
        )
        submitted = st.form_submit_button("Plan My Trip", type="primary")

        if submitted and return_date < outbound_date:
            st.error("Return date cannot be before outbound date.")
            return submitted, ""

    final_query = build_enriched_query(
        notes=notes,
        departure_city=departure_city.strip() or "Ahmedabad",
        arrival_city=arrival_city.strip() or "Goa",
        travelers=int(travelers),
        outbound_date=outbound_date,
        return_date=return_date,
        budget_type=budget_type,
    )
    return submitted, final_query.strip()

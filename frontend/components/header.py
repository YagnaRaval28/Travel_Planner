import streamlit as st


def render_header() -> None:
    st.markdown(
        """
<section class="tp-hero">
  <h1>Travel Planner</h1>
  <p>Build your full trip plan in one place: routes, stays, budget, itinerary, and booking handoff.</p>
  <div class="tp-chip-row">
    <span class="tp-chip">Live Cost Estimation</span>
    <span class="tp-chip">Day-Wise Itinerary</span>
    <span class="tp-chip">Direct Booking Links</span>
  </div>
</section>
        """,
        unsafe_allow_html=True,
    )

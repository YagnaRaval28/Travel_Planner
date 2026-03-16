from collections.abc import Mapping
from typing import Any
import webbrowser
import re

import streamlit as st


def _value_or_na(value: Any) -> str:
    if value is None:
        return "N/A"
    text = str(value).strip()
    return text if text else "N/A"


def _format_inr(value: Any) -> str:
    try:
        amount = int(value)
        return f"Rs {amount:,.0f}"
    except (TypeError, ValueError):
        return "N/A"


def _render_booking_links(links: Any) -> None:
    if not isinstance(links, list) or not links:
        st.write("N/A")
        return

    rendered = False
    for link in links:
        if not isinstance(link, Mapping):
            continue
        label = _value_or_na(link.get("label"))
        url = _value_or_na(link.get("url"))
        if url != "N/A":
            rendered = True
            st.markdown(f"- [{label}]({url})")

    if not rendered:
        st.write("N/A")


def _extract_daily_spend_split(itinerary_text: str) -> tuple[list[str], str]:
    lines = itinerary_text.splitlines()
    start_index = -1
    start_tokens = (
        "estimated daily spend split",
        "daily spend split (est. inr)",
        "daily spend split",
    )
    for idx, raw in enumerate(lines):
        lowered = raw.lower()
        if any(token in lowered for token in start_tokens):
            start_index = idx
            break

    if start_index == -1:
        return [], ""

    daily_lines: list[str] = []
    total_line = ""
    stop_patterns = (
        "booking & packing checklist",
        "practical tips",
        "final checklist",
    )

    for raw in lines[start_index + 1 :]:
        text = raw.strip()
        lower = text.lower()
        if not text:
            continue
        if text.startswith("#"):
            break
        if any(pattern in lower for pattern in stop_patterns):
            break

        cleaned = re.sub(r"^[\-\*\u2022]+\s*", "", text).strip()
        is_total_line = bool(
            re.match(
                r"(?i)^(total estimated (trip )?(budget|cost)|estimated total (trip )?(budget|cost))",
                cleaned,
            )
        )
        if is_total_line:
            total_line = cleaned
            continue

        if re.match(r"(?i)^day\s*\d+", cleaned):
            daily_lines.append(cleaned)

    return daily_lines, total_line


def _daily_lines_from_breakdown(breakdown: Any) -> list[str]:
    lines: list[str] = []
    if not isinstance(breakdown, list):
        return lines

    for item in breakdown:
        if not isinstance(item, Mapping):
            continue
        category = str(item.get("category", "")).strip()
        if not re.match(r"(?i)^day\s*\d+\b", category):
            continue
        amount = _format_inr(item.get("amount_inr"))
        if amount != "N/A":
            lines.append(f"{category}: {amount}")
    return lines


def _render_trip_overview(result: Mapping[str, Any]) -> None:
    st.markdown('<div class="tp-section-title">Trip Snapshot</div>', unsafe_allow_html=True)
    if result.get("memory_hit") is True:
        cached_at = _value_or_na(result.get("memory_cached_at"))
        st.info(f"Returned from memory cache. Cached at: {cached_at}")

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Departure", _value_or_na(result.get("departure_city")))
        st.caption(f"Code: {_value_or_na(result.get('departure_city_code'))}")
    with col2:
        st.metric("Arrival", _value_or_na(result.get("arrive_city")))
        st.caption(f"Code: {_value_or_na(result.get('arrive_city_code'))}")
    with col3:
        st.metric("Estimated Budget", _format_inr(result.get("estimated_total_expense_inr")))
        source = _value_or_na(result.get("budget_source")).replace("_", " ").title()
        caption = (
            f"{_value_or_na(result.get('outbound_date'))} to {_value_or_na(result.get('return_date'))} "
            f"| Type: {_value_or_na(result.get('budget_type')).title()}"
        )
        if source != "N/A":
            caption = f"{caption} | Source: {source}"
        st.caption(caption)


def _render_expense_section(result: Mapping[str, Any]) -> None:
    itinerary_text = str(result.get("itinerary_plan", ""))
    daily_split_lines, total_estimated_line = _extract_daily_spend_split(itinerary_text)
    if not daily_split_lines:
        daily_split_lines = _daily_lines_from_breakdown(result.get("expense_breakdown"))

    total = result.get("estimated_total_expense_inr")
    subtotal = result.get("subtotal_expense_inr")
    contingency = result.get("contingency_expense_inr")
    travelers = result.get("traveler_count")
    days = result.get("trip_days")

    st.markdown('<div class="tp-section-title">Estimated Trip Expense</div>', unsafe_allow_html=True)

    if daily_split_lines:
        computed_total = _format_inr(total)
        if computed_total != "N/A":
            total_estimated_line = f"Total Estimated Trip Cost: {computed_total}"
        st.markdown("**Estimated Daily Spend Split (INR)**")
        st.markdown('<div class="tp-card">', unsafe_allow_html=True)
        for line in daily_split_lines:
            st.markdown(f"- {line}")
        if total_estimated_line:
            st.markdown(f"**{total_estimated_line}**")
        st.markdown("</div>", unsafe_allow_html=True)

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Estimated Total", _format_inr(total))
    col2.metric("Subtotal", _format_inr(subtotal))
    col3.metric("Contingency", _format_inr(contingency))
    col4.metric("Travelers / Days", f"{_value_or_na(travelers)} / {_value_or_na(days)}")

    st.markdown("**Category Breakdown**")
    breakdown = result.get("expense_breakdown")
    if isinstance(breakdown, list) and breakdown:
        for item in breakdown:
            if not isinstance(item, Mapping):
                continue
            category = _value_or_na(item.get("category"))
            amount = _format_inr(item.get("amount_inr"))
            st.markdown(f"- **{category}**: {amount}")
    else:
        st.write("N/A")

    assumptions = result.get("expense_assumptions")
    if isinstance(assumptions, list) and assumptions:
        with st.expander("Assumptions and Data Sources"):
            for item in assumptions:
                text = str(item).strip()
                if text:
                    st.markdown(f"- {text}")


def _render_recommendations_tab(result: Mapping[str, Any]) -> None:
    hotel_col, flight_col = st.columns(2)

    with hotel_col:
        st.markdown('<div class="tp-section-title">Hotel Suggestion</div>', unsafe_allow_html=True)
        st.markdown('<div class="tp-card">', unsafe_allow_html=True)
        st.write(_value_or_na(result.get("hotel_suggestion")))
        st.markdown("**Book Hotel:**")
        _render_booking_links(result.get("hotel_booking_links"))
        st.markdown("</div>", unsafe_allow_html=True)

    with flight_col:
        st.markdown('<div class="tp-section-title">Flight Suggestion</div>', unsafe_allow_html=True)
        st.markdown('<div class="tp-card">', unsafe_allow_html=True)
        st.write(_value_or_na(result.get("flight_suggestion")))
        st.markdown("**Book Flight Tickets:**")
        _render_booking_links(result.get("flight_booking_links"))
        st.markdown("</div>", unsafe_allow_html=True)


def _render_itinerary_tab(result: Mapping[str, Any]) -> None:
    st.markdown('<div class="tp-section-title">Complete Itinerary</div>', unsafe_allow_html=True)
    itinerary = _value_or_na(result.get("itinerary_plan"))
    st.markdown('<div class="tp-card">', unsafe_allow_html=True)
    if itinerary == "N/A":
        st.write("N/A")
    else:
        st.markdown(itinerary)
    st.markdown("</div>", unsafe_allow_html=True)


def _render_direct_booking_section(result: Mapping[str, Any]) -> None:
    st.markdown('<div class="tp-section-title">Direct Booking Agent</div>', unsafe_allow_html=True)
    st.markdown('<div class="tp-card">', unsafe_allow_html=True)
    st.write(_value_or_na(result.get("booking_agent_message")))

    flight_url = str(result.get("direct_flight_booking_link", "")).strip()
    hotel_url = str(result.get("direct_hotel_booking_link", "")).strip()

    col1, col2 = st.columns(2)
    with col1:
        if flight_url:
            if hasattr(st, "link_button"):
                st.link_button("Direct Book Flight", flight_url, type="primary")
            else:
                st.markdown(f"[Direct Book Flight]({flight_url})")
        else:
            st.write("No direct flight booking link available.")
    with col2:
        if hotel_url:
            if hasattr(st, "link_button"):
                st.link_button("Direct Book Hotel", hotel_url)
            else:
                st.markdown(f"[Direct Book Hotel]({hotel_url})")
        else:
            st.write("No direct hotel booking link available.")

    if st.button("Start Assisted Booking", key="assisted_booking"):
        opened_any = False
        if flight_url:
            webbrowser.open_new_tab(flight_url)
            opened_any = True
        if hotel_url:
            webbrowser.open_new_tab(hotel_url)
            opened_any = True

        if opened_any:
            st.success(
                "Opened booking page(s) in your browser. "
                "Complete traveler details, payment, and OTP manually."
            )
        else:
            st.warning("No valid direct booking links available to open.")

    st.markdown("</div>", unsafe_allow_html=True)


def render_results(result: Mapping[str, Any]) -> None:
    _render_trip_overview(result)

    tab_reco, tab_budget, tab_itinerary, tab_booking = st.tabs(
        ["Recommendations", "Budget", "Itinerary", "Booking"]
    )

    with tab_reco:
        _render_recommendations_tab(result)
    with tab_budget:
        _render_expense_section(result)
    with tab_itinerary:
        _render_itinerary_tab(result)
    with tab_booking:
        _render_direct_booking_section(result)

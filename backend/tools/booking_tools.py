from langchain_core.tools import tool


def _pick_preferred_link(
    links: list[dict[str, str]],
    preferred_labels: list[str],
) -> str:
    if not isinstance(links, list):
        return ""

    for preferred in preferred_labels:
        for item in links:
            label = str(item.get("label", "")).strip().lower()
            url = str(item.get("url", "")).strip()
            if preferred.lower() in label and url:
                return url

    for item in links:
        url = str(item.get("url", "")).strip()
        if url:
            return url
    return ""


@tool
def direct_booking_tool(
    flight_booking_links: list[dict[str, str]],
    hotel_booking_links: list[dict[str, str]],
    budget_type: str,
    traveler_count: int,
) -> dict[str, str]:
    """Select direct booking links for flight and hotel."""
    budget = (budget_type or "").strip().lower()

    if "budget" in budget:
        flight_priority = [
            "Google Flights (Direct Route Link)",
            "Google Flights",
            "Skyscanner (Direct Route Link)",
            "MakeMyTrip (Direct Route Link)",
        ]
        hotel_priority = ["Booking.com", "Google Hotels", "MakeMyTrip Hotels"]
    elif "luxury" in budget:
        flight_priority = [
            "Google Flights (Direct Route Link)",
            "Google Flights",
            "MakeMyTrip (Direct Route Link)",
            "Skyscanner (Direct Route Link)",
        ]
        hotel_priority = ["Booking.com", "Hotels.com", "Google Hotels"]
    else:
        flight_priority = [
            "Google Flights (Direct Route Link)",
            "Google Flights",
            "MakeMyTrip (Direct Route Link)",
            "Skyscanner (Direct Route Link)",
        ]
        hotel_priority = ["Booking.com", "Google Hotels", "MakeMyTrip Hotels"]

    flight_url = _pick_preferred_link(flight_booking_links, flight_priority)
    hotel_url = _pick_preferred_link(hotel_booking_links, hotel_priority)

    message = (
        f"Prepared direct booking links for {max(1, int(traveler_count))} traveler(s). "
        "Open the links to continue checkout on provider websites. "
        "Payment and OTP must be completed by the user for security."
    )

    return {
        "direct_flight_booking_link": flight_url,
        "direct_hotel_booking_link": hotel_url,
        "booking_agent_message": message,
    }

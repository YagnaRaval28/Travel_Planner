from backend.app import run_query


def _to_int(value: object, default: int = 0) -> int:
    try:
        return int(value)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return default


def main() -> None:
    user_query = input("Enter your trip request: ").strip()
    if not user_query:
        user_query = (
            "I want to travel from Ahmedabad to Goa starting from 2026-04-10 for 7 days "
            "on a mid-range budget."
        )

    result = run_query(user_query)
    print("\nTrip details:")
    print(f"- Departure: {result.get('departure_city')} ({result.get('departure_city_code')})")
    print(f"- Arrival: {result.get('arrive_city')} ({result.get('arrive_city_code')})")
    print(f"- Outbound: {result.get('outbound_date')}")
    print(f"- Return: {result.get('return_date')}")
    print(
        f"- Estimated Budget: Rs {_to_int(result.get('estimated_total_expense_inr')):,} "
        f"(Type: {result.get('budget_type')})"
    )
    print("\nHotel suggestion:")
    print(result.get("hotel_suggestion"))
    print("Book hotel:")
    for link in result.get("hotel_booking_links", []):
        label = link.get("label", "Booking Website")
        url = link.get("url", "")
        if url:
            print(f"- {label}: {url}")
    print("\nFlight suggestion:")
    print(result.get("flight_suggestion"))
    print("Book flight tickets:")
    for link in result.get("flight_booking_links", []):
        label = link.get("label", "Booking Website")
        url = link.get("url", "")
        if url:
            print(f"- {label}: {url}")
    print("\nEstimated trip expense:")
    print(f"- Total: Rs {_to_int(result.get('estimated_total_expense_inr')):,}")
    print(f"- Travelers: {result.get('traveler_count', 'N/A')}")
    print(f"- Trip days: {result.get('trip_days', 'N/A')}")
    print("- Breakdown:")
    for item in result.get("expense_breakdown", []):
        category = item.get("category", "Category")
        amount = _to_int(item.get("amount_inr"))
        print(f"  - {category}: Rs {amount:,}")
    print(f"- Subtotal: Rs {_to_int(result.get('subtotal_expense_inr')):,}")
    print(f"- Contingency: Rs {_to_int(result.get('contingency_expense_inr')):,}")
    print("- Assumptions:")
    for assumption in result.get("expense_assumptions", []):
        print(f"  - {assumption}")
    print("\nComplete itinerary:")
    print(result.get("itinerary_plan", "N/A"))
    print("\nDirect booking agent:")
    print(result.get("booking_agent_message", "N/A"))
    if result.get("direct_flight_booking_link"):
        print(f"- Direct Book Flight: {result.get('direct_flight_booking_link')}")
    if result.get("direct_hotel_booking_link"):
        print(f"- Direct Book Hotel: {result.get('direct_hotel_booking_link')}")


if __name__ == "__main__":
    main()

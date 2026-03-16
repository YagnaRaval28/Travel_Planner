from langchain_core.tools import tool

from backend.services.llm import llm


def _message_to_text(response: object) -> str:
    return getattr(response, "content", str(response))


@tool
def itinerary_tool(
    query: str,
    departure_city: str,
    arrive_city: str,
    outbound_date: str,
    return_date: str,
    budget_type: str,
    traveler_count: int,
    trip_days: int,
    hotel_suggestion: str,
    flight_suggestion: str,
    estimated_total_expense_inr: int,
) -> str:
    """Generate a complete day-wise itinerary for the trip."""
    prompt = (
        "You are an expert travel planner.\n"
        "Create a complete itinerary in markdown.\n"
        f"User request: {query}\n"
        f"Departure city: {departure_city}\n"
        f"Destination city: {arrive_city}\n"
        f"Outbound date: {outbound_date}\n"
        f"Return date: {return_date}\n"
        f"Budget type: {budget_type}\n"
        f"Travelers: {traveler_count}\n"
        f"Trip days: {trip_days}\n"
        f"Recommended hotel: {hotel_suggestion}\n"
        f"Recommended flight: {flight_suggestion}\n"
        f"Estimated total budget (INR): {estimated_total_expense_inr}\n\n"
        "Output requirements:\n"
        "1. Start with a short trip summary.\n"
        "2. Provide day-wise plan from Day 1 to Day N.\n"
        "3. For each day include morning, afternoon, evening, and meal ideas.\n"
        "4. Include local transport guidance and practical tips.\n"
        "5. For each day, include a 'Daily Spend Split (Est. INR)' block with itemized costs and a final 'Total: <amount>' line.\n"
        "6. End with a compact checklist for booking and packing.\n"
        "7. Add one final line near the end: 'Total Estimated Trip Cost: <amount> INR'.\n"
        "8. Keep it practical and concise, avoid generic filler."
    )
    response = llm.invoke(prompt)
    return _message_to_text(response)

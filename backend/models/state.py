from typing import TypedDict


class State(TypedDict, total=False):
    query: str
    departure_city: str
    arrive_city: str
    departure_city_code: str
    arrive_city_code: str
    outbound_date: str
    return_date: str
    budget_type: str
    hotel_suggestion: str
    hotel_booking_links: list[dict[str, str]]
    flight_suggestion: str
    flight_booking_links: list[dict[str, str]]
    traveler_count: int
    trip_days: int
    expense_breakdown: list[dict[str, object]]
    subtotal_expense_inr: int
    contingency_expense_inr: int
    estimated_total_expense_inr: int
    itinerary_daily_breakdown: list[dict[str, object]]
    itinerary_estimated_total_inr: int
    budget_source: str
    expense_assumptions: list[str]
    itinerary_plan: str
    booking_agent_message: str
    direct_flight_booking_link: str
    direct_hotel_booking_link: str
    memory_hit: bool
    memory_cached_at: str

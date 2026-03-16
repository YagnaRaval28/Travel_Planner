from backend.models.state import State
from backend.tools.itinerary_tools import itinerary_tool


def itinerary_node(state: State) -> State:
    itinerary = itinerary_tool.invoke(
        {
            "query": state["query"],
            "departure_city": state["departure_city"],
            "arrive_city": state["arrive_city"],
            "outbound_date": state["outbound_date"],
            "return_date": state["return_date"],
            "budget_type": state["budget_type"],
            "traveler_count": int(state.get("traveler_count", 1)),
            "trip_days": int(state.get("trip_days", 5)),
            "hotel_suggestion": state.get("hotel_suggestion", ""),
            "flight_suggestion": state.get("flight_suggestion", ""),
            "estimated_total_expense_inr": int(state.get("estimated_total_expense_inr", 0)),
        }
    )
    return {"itinerary_plan": itinerary}


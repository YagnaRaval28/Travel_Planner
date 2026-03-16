from backend.models.state import State
from backend.tools.booking_tools import direct_booking_tool


def booking_node(state: State) -> State:
    result = direct_booking_tool.invoke(
        {
            "flight_booking_links": state.get("flight_booking_links", []),
            "hotel_booking_links": state.get("hotel_booking_links", []),
            "budget_type": state.get("budget_type", ""),
            "traveler_count": int(state.get("traveler_count", 1)),
        }
    )
    return {
        "direct_flight_booking_link": result.get("direct_flight_booking_link", ""),
        "direct_hotel_booking_link": result.get("direct_hotel_booking_link", ""),
        "booking_agent_message": result.get("booking_agent_message", ""),
    }


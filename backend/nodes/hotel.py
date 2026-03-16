from backend.models.state import State
from backend.services.booking_links import build_hotel_booking_links
from backend.tools.travel_tools import hotel_tool


def hotel_node(state: State) -> State:
    hotel_suggestion = hotel_tool.invoke(
        {"arrive_city": state["arrive_city"], "hotel_type": state["budget_type"]}
    )
    booking_links = build_hotel_booking_links(
        arrive_city=state["arrive_city"],
        hotel_type=state.get("budget_type"),
        checkin_date=state.get("outbound_date"),
        checkout_date=state.get("return_date"),
        query=state.get("query", ""),
    )
    return {
        "hotel_suggestion": hotel_suggestion,
        "hotel_booking_links": booking_links,
    }

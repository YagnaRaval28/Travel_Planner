from backend.models.state import State
from backend.services.booking_links import build_flight_booking_links
from backend.tools.travel_tools import flight_tool


def flight_node(state: State) -> State:
    flight_suggestion = flight_tool.invoke(
        {
            "departure_city_code": state["departure_city_code"],
            "arrive_city_code": state["arrive_city_code"],
            "outbound_date": state["outbound_date"],
            "return_date": state["return_date"],
        }
    )
    booking_links = build_flight_booking_links(
        departure_city_code=state["departure_city_code"],
        arrive_city_code=state["arrive_city_code"],
        outbound_date=state["outbound_date"],
        return_date=state["return_date"],
        query=state.get("query", ""),
    )
    return {
        "flight_suggestion": flight_suggestion,
        "flight_booking_links": booking_links,
    }

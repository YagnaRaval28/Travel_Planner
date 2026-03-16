from langgraph.graph import END, START, StateGraph

from backend.models.state import State
from backend.nodes.booking import booking_node
from backend.nodes.detail import detail_node
from backend.nodes.expense import expense_node
from backend.nodes.flight import flight_node
from backend.nodes.hotel import hotel_node
from backend.nodes.itinerary import itinerary_node


def build_workflow():
    graph = StateGraph(State)
    graph.add_node("detail", detail_node)
    graph.add_node("hotel", hotel_node)
    graph.add_node("flight", flight_node)
    graph.add_node("expense", expense_node)
    graph.add_node("itinerary", itinerary_node)
    graph.add_node("booking", booking_node)

    graph.add_edge(START, "detail")
    graph.add_edge("detail", "hotel")
    graph.add_edge("hotel", "flight")
    graph.add_edge("flight", "expense")
    graph.add_edge("expense", "itinerary")
    graph.add_edge("itinerary", "booking")
    graph.add_edge("booking", END)
    return graph.compile()

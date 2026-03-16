from backend.models.state import State
from backend.tools.expense_tools import trip_expense_tool


def expense_node(state: State) -> State:
    estimate = trip_expense_tool.invoke(
        {
            "query": state["query"],
            "departure_city_code": state["departure_city_code"],
            "arrive_city_code": state["arrive_city_code"],
            "arrive_city": state["arrive_city"],
            "outbound_date": state["outbound_date"],
            "return_date": state["return_date"],
            "budget_type": state["budget_type"],
        }
    )
    return {
        "traveler_count": estimate.get("traveler_count"),
        "trip_days": estimate.get("trip_days"),
        "expense_breakdown": estimate.get("expense_breakdown"),
        "subtotal_expense_inr": estimate.get("subtotal_expense_inr"),
        "contingency_expense_inr": estimate.get("contingency_expense_inr"),
        "estimated_total_expense_inr": estimate.get("estimated_total_expense_inr"),
        "expense_assumptions": estimate.get("expense_assumptions"),
    }


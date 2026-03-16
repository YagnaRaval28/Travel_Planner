from langchain_core.tools import tool

from backend.services.expense_estimator import estimate_trip_expense


@tool
def trip_expense_tool(
    query: str,
    departure_city_code: str,
    arrive_city_code: str,
    arrive_city: str,
    outbound_date: str,
    return_date: str,
    budget_type: str,
) -> dict[str, object]:
    """Estimate total trip expense in INR with category-wise breakdown."""
    return estimate_trip_expense(
        query=query,
        departure_city_code=departure_city_code,
        arrive_city_code=arrive_city_code,
        arrive_city=arrive_city,
        outbound_date=outbound_date,
        return_date=return_date,
        budget_type=budget_type,
    )


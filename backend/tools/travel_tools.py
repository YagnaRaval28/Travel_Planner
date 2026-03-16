import json

import serpapi
from langchain_core.tools import tool

from backend.config.settings import SERP_API_KEY
from backend.services.llm import llm


def _message_to_text(response: object) -> str:
    return getattr(response, "content", str(response))


@tool
def hotel_tool(arrive_city: str, hotel_type: str) -> str:
    """Find hotel options in a city and return a final recommendation."""
    params = {
        "api_key": SERP_API_KEY,
        "engine": "google",
        "q": f"{hotel_type} hotels in {arrive_city}",
        "google_domain": "google.com",
        "gl": "us",
        "hl": "en",
    }
    results = serpapi.search(params).data
    top_hotels = results.get("organic_results", [])[:5]

    prompt = (
        "You are a travel planner. Pick 1-2 best hotel options for this user.\n"
        f"City: {arrive_city}\n"
        f"Budget style: {hotel_type}\n"
        f"Search results: {json.dumps(top_hotels, ensure_ascii=True)}\n"
        "Return a concise recommendation with reason and approximate price if available."
    )
    response = llm.invoke(prompt)
    return _message_to_text(response)


@tool
def flight_tool(
    departure_city_code: str,
    arrive_city_code: str,
    outbound_date: str,
    return_date: str,
) -> str:
    """Find flight options and return a concise recommendation."""
    params = {
        "api_key": SERP_API_KEY,
        "engine": "google_flights",
        "hl": "en",
        "gl": "us",
        "departure_id": departure_city_code,
        "arrival_id": arrive_city_code,
        "outbound_date": outbound_date,
        "return_date": return_date,
        "currency": "INR",
    }
    results = serpapi.search(params).data
    selected = {
        "best_flights": results.get("best_flights", [])[:3],
        "other_flights": results.get("other_flights", [])[:3],
    }

    prompt = (
        "You are a travel planner. Recommend the best flight option.\n"
        f"Route: {departure_city_code} -> {arrive_city_code}\n"
        f"Outbound: {outbound_date}\n"
        f"Return: {return_date}\n"
        f"Flight results: {json.dumps(selected, ensure_ascii=True)}\n"
        "Return the chosen option with short reasoning."
    )
    response = llm.invoke(prompt)
    return _message_to_text(response)


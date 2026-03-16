import math
import re
from datetime import datetime
from statistics import median
from typing import Any

import serpapi

from backend.config.settings import SERP_API_KEY


CURRENCY_PATTERN = re.compile(
    r"(?i)(?:INR|RS\.?|RUP(?:EE|EES)?|\u20B9)\s*([0-9][0-9,]*(?:\.[0-9]{1,2})?)"
)
NUMBER_PATTERN = re.compile(r"([0-9][0-9,]*(?:\.[0-9]{1,2})?)")


def _normalize_budget_type(value: str) -> str:
    text = (value or "").strip().lower()
    if any(word in text for word in ("luxury", "premium", "5 star", "five star")):
        return "luxury"
    if any(word in text for word in ("budget", "cheap", "economy", "low")):
        return "budget"
    return "mid-range"


def _extract_traveler_count(query: str) -> int:
    text = (query or "").lower()

    family_match = re.search(r"family\s+of\s+(\d+)", text)
    if family_match:
        return max(1, int(family_match.group(1)))

    group_match = re.search(
        r"(\d+)\s*(people|persons|travellers|travelers|adults|guests|pax)", text
    )
    if group_match:
        return max(1, int(group_match.group(1)))

    if "couple" in text:
        return 2

    solo_tokens = ("solo", "myself", "just me", "single traveler")
    if any(token in text for token in solo_tokens):
        return 1

    return 1


def _parse_date(value: str) -> datetime | None:
    text = (value or "").strip()
    if not text:
        return None

    formats = ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y", "%d %B %Y", "%d %b %Y")
    for fmt in formats:
        try:
            return datetime.strptime(text, fmt)
        except ValueError:
            continue
    return None


def _trip_days(outbound_date: str, return_date: str) -> int:
    start = _parse_date(outbound_date)
    end = _parse_date(return_date)
    if not start or not end:
        return 5

    days = (end - start).days
    if days <= 0:
        return 1
    return days


def _to_inr_int(value: str | int | float, key_hint: str = "") -> int | None:
    if isinstance(value, (int, float)):
        if any(token in key_hint for token in ("price", "fare", "cost", "rate", "amount")):
            amount = int(value)
            return amount if 100 <= amount <= 2_000_000 else None
        return None

    text = str(value)
    currency_match = CURRENCY_PATTERN.search(text)
    if currency_match:
        amount = int(float(currency_match.group(1).replace(",", "")))
        return amount if 100 <= amount <= 2_000_000 else None

    # Fallback: only trust plain numbers when keys imply pricing fields.
    if any(token in key_hint for token in ("price", "fare", "cost", "rate", "amount")):
        number_match = NUMBER_PATTERN.search(text)
        if number_match:
            amount = int(float(number_match.group(1).replace(",", "")))
            if 100 <= amount <= 2_000_000:
                return amount
    return None


def _extract_price_candidates(payload: Any) -> list[int]:
    prices: list[int] = []

    def walk(item: Any, key_hint: str = "") -> None:
        if isinstance(item, dict):
            for key, value in item.items():
                walk(value, str(key).lower())
            return

        if isinstance(item, list):
            for value in item:
                walk(value, key_hint)
            return

        amount = _to_inr_int(item, key_hint)
        if amount is not None:
            prices.append(amount)

    walk(payload)
    return prices


def _search_google(query: str, *, engine: str = "google", **extra: Any) -> dict[str, Any]:
    params = {
        "api_key": SERP_API_KEY,
        "engine": engine,
        "hl": "en",
        "gl": "us",
        **extra,
    }
    if engine == "google":
        params["google_domain"] = "google.com"
        params["q"] = query

    try:
        return serpapi.search(params).data
    except Exception:
        return {}


def _pick_price(prices: list[int], *, min_value: int, max_value: int, mode: str) -> int | None:
    filtered = [value for value in prices if min_value <= value <= max_value]
    if not filtered:
        return None
    if mode == "min":
        return int(min(filtered))
    return int(median(filtered))


def _estimate_from_queries(
    queries: list[str],
    *,
    min_value: int,
    max_value: int,
    mode: str = "median",
) -> tuple[int | None, str]:
    for query in queries:
        result = _search_google(query, engine="google")
        if not result:
            continue
        prices = _extract_price_candidates(result)
        chosen = _pick_price(prices, min_value=min_value, max_value=max_value, mode=mode)
        if chosen is not None:
            return chosen, f"google_search: {query}"
    return None, "unavailable"


def _fetch_flight_price_per_person(
    departure_city_code: str,
    arrive_city_code: str,
    outbound_date: str,
    return_date: str,
    budget_type: str,
) -> tuple[int, str]:
    flight_result = _search_google(
        "",
        engine="google_flights",
        departure_id=departure_city_code,
        arrival_id=arrive_city_code,
        outbound_date=outbound_date,
        return_date=return_date,
        currency="INR",
    )
    prices = _extract_price_candidates(flight_result)
    chosen = _pick_price(prices, min_value=2_500, max_value=500_000, mode="min")
    if chosen is not None:
        return chosen, "google_flights live fares"

    fallback_queries = [
        (
            f"{budget_type} round trip flight fare from {departure_city_code} "
            f"to {arrive_city_code} in INR"
        ),
        f"round trip airfare {departure_city_code} to {arrive_city_code} INR",
    ]
    fallback, source = _estimate_from_queries(
        fallback_queries,
        min_value=2_500,
        max_value=500_000,
        mode="median",
    )
    if fallback is not None:
        return fallback, source
    return 0, "unavailable"


def _fetch_hotel_price_per_room_per_night(arrive_city: str, budget_type: str) -> tuple[int, str]:
    queries = [
        f"{budget_type} hotel price per night in {arrive_city} in INR",
        f"average hotel cost per night in {arrive_city} in INR",
    ]
    estimate, source = _estimate_from_queries(
        queries,
        min_value=500,
        max_value=200_000,
        mode="median",
    )
    if estimate is not None:
        return estimate, source
    return 0, "unavailable"


def _fetch_daily_cost_per_person(
    *,
    category: str,
    arrive_city: str,
    budget_type: str,
    min_value: int,
    max_value: int,
) -> tuple[int, str]:
    queries = [
        f"average {category} cost per person per day in {arrive_city} in INR for {budget_type} travelers",
        f"daily {category} expense in {arrive_city} in INR",
    ]
    estimate, source = _estimate_from_queries(
        queries,
        min_value=min_value,
        max_value=max_value,
        mode="median",
    )
    if estimate is not None:
        return estimate, source
    return 0, "unavailable"


def _fetch_insurance_cost_per_person(arrive_city: str) -> tuple[int, str]:
    queries = [
        f"average travel insurance cost per person for trip to {arrive_city} in INR",
        f"travel insurance premium India trip in INR",
    ]
    estimate, source = _estimate_from_queries(
        queries,
        min_value=100,
        max_value=50_000,
        mode="median",
    )
    if estimate is not None:
        return estimate, source
    return 0, "unavailable"


def _fetch_visa_document_cost_per_person(arrive_city: str) -> tuple[int, str]:
    queries = [
        f"tourist visa fee for Indian citizens to {arrive_city} in INR",
        f"visa charges for {arrive_city} in INR",
    ]
    estimate, source = _estimate_from_queries(
        queries,
        min_value=100,
        max_value=200_000,
        mode="median",
    )
    if estimate is not None:
        return estimate, source
    # No reliable number found. Could be domestic route with no visa requirement.
    return 0, "unavailable (possibly domestic/no visa)"


def _fill_missing_dynamic_values(
    *,
    food_per_person_per_day: int,
    local_transport_per_person_per_day: int,
    activities_per_person_per_day: int,
    misc_per_person_per_day: int,
    hotel_per_room_per_night: int,
    trip_days: int,
) -> tuple[int, int, int, int]:
    # Derived fallback values come from already discovered dynamic costs in this run.
    known_daily = [
        value
        for value in (
            food_per_person_per_day,
            local_transport_per_person_per_day,
            activities_per_person_per_day,
            misc_per_person_per_day,
        )
        if value > 0
    ]

    if not known_daily and hotel_per_room_per_night > 0:
        inferred_daily = max(1, hotel_per_room_per_night // 3)
        known_daily = [inferred_daily]

    baseline = int(median(known_daily)) if known_daily else 0
    fallback_local = max(0, baseline // 2)
    fallback_activities = max(0, baseline)
    fallback_misc = max(0, baseline // 3)
    fallback_food = max(0, baseline)

    if food_per_person_per_day <= 0:
        food_per_person_per_day = fallback_food
    if local_transport_per_person_per_day <= 0:
        local_transport_per_person_per_day = fallback_local
    if activities_per_person_per_day <= 0:
        activities_per_person_per_day = fallback_activities
    if misc_per_person_per_day <= 0:
        misc_per_person_per_day = fallback_misc

    # Last resort: if everything is still zero, use average hotel-night spread.
    if (
        food_per_person_per_day <= 0
        and local_transport_per_person_per_day <= 0
        and activities_per_person_per_day <= 0
        and misc_per_person_per_day <= 0
        and hotel_per_room_per_night > 0
        and trip_days > 0
    ):
        derived = max(1, hotel_per_room_per_night // max(trip_days, 1))
        food_per_person_per_day = derived
        local_transport_per_person_per_day = max(1, derived // 2)
        activities_per_person_per_day = derived
        misc_per_person_per_day = max(1, derived // 3)

    return (
        food_per_person_per_day,
        local_transport_per_person_per_day,
        activities_per_person_per_day,
        misc_per_person_per_day,
    )


def estimate_trip_expense(
    query: str,
    departure_city_code: str,
    arrive_city_code: str,
    arrive_city: str,
    outbound_date: str,
    return_date: str,
    budget_type: str,
) -> dict[str, object]:
    normalized_budget = _normalize_budget_type(budget_type)
    travelers = _extract_traveler_count(query)
    days = _trip_days(outbound_date, return_date)
    nights = max(days, 1)
    rooms = max(1, math.ceil(travelers / 2))

    flight_per_person, flight_source = _fetch_flight_price_per_person(
        departure_city_code=departure_city_code,
        arrive_city_code=arrive_city_code,
        outbound_date=outbound_date,
        return_date=return_date,
        budget_type=normalized_budget,
    )
    hotel_per_room_per_night, hotel_source = _fetch_hotel_price_per_room_per_night(
        arrive_city=arrive_city,
        budget_type=normalized_budget,
    )

    food_per_person_per_day, food_source = _fetch_daily_cost_per_person(
        category="food",
        arrive_city=arrive_city,
        budget_type=normalized_budget,
        min_value=100,
        max_value=30_000,
    )
    local_transport_per_person_per_day, local_source = _fetch_daily_cost_per_person(
        category="local transport",
        arrive_city=arrive_city,
        budget_type=normalized_budget,
        min_value=50,
        max_value=20_000,
    )
    activities_per_person_per_day, activities_source = _fetch_daily_cost_per_person(
        category="sightseeing and activities",
        arrive_city=arrive_city,
        budget_type=normalized_budget,
        min_value=100,
        max_value=50_000,
    )
    misc_per_person_per_day, misc_source = _fetch_daily_cost_per_person(
        category="miscellaneous travel",
        arrive_city=arrive_city,
        budget_type=normalized_budget,
        min_value=50,
        max_value=20_000,
    )
    insurance_per_person, insurance_source = _fetch_insurance_cost_per_person(arrive_city)
    visa_and_documents_per_person, visa_source = _fetch_visa_document_cost_per_person(arrive_city)

    (
        food_per_person_per_day,
        local_transport_per_person_per_day,
        activities_per_person_per_day,
        misc_per_person_per_day,
    ) = _fill_missing_dynamic_values(
        food_per_person_per_day=food_per_person_per_day,
        local_transport_per_person_per_day=local_transport_per_person_per_day,
        activities_per_person_per_day=activities_per_person_per_day,
        misc_per_person_per_day=misc_per_person_per_day,
        hotel_per_room_per_night=hotel_per_room_per_night,
        trip_days=days,
    )

    flight_total = flight_per_person * travelers
    hotel_total = hotel_per_room_per_night * rooms * nights
    food_total = food_per_person_per_day * travelers * days
    local_transport_total = local_transport_per_person_per_day * travelers * days
    activities_total = activities_per_person_per_day * travelers * days
    misc_total = misc_per_person_per_day * travelers * days
    insurance_total = insurance_per_person * travelers
    visa_and_documents_total = visa_and_documents_per_person * travelers

    subtotal = (
        flight_total
        + hotel_total
        + food_total
        + local_transport_total
        + activities_total
        + misc_total
        + insurance_total
        + visa_and_documents_total
    )
    contingency = int(round(subtotal * 0.10))
    grand_total = subtotal + contingency

    breakdown: list[dict[str, object]] = [
        {"category": "Flights (round trip)", "amount_inr": int(flight_total)},
        {"category": "Hotel Stay", "amount_inr": int(hotel_total)},
        {"category": "Food", "amount_inr": int(food_total)},
        {"category": "Local Transport", "amount_inr": int(local_transport_total)},
        {"category": "Activities and Sightseeing", "amount_inr": int(activities_total)},
        {"category": "Miscellaneous", "amount_inr": int(misc_total)},
        {"category": "Travel Insurance", "amount_inr": int(insurance_total)},
        {"category": "Visa and Documents", "amount_inr": int(visa_and_documents_total)},
    ]

    assumptions = [
        f"Estimated for {travelers} traveler(s), {days} day(s), {nights} night(s), {rooms} room(s).",
        f"Budget style interpreted as: {normalized_budget}.",
        f"Flight source: {flight_source}.",
        f"Hotel source: {hotel_source}.",
        f"Food source: {food_source}.",
        f"Local transport source: {local_source}.",
        f"Activities source: {activities_source}.",
        f"Miscellaneous source: {misc_source}.",
        f"Insurance source: {insurance_source}.",
        f"Visa/documents source: {visa_source}.",
        "Where Google cost data was missing, values were derived from other dynamically found trip costs.",
        "Contingency buffer: 10% of subtotal.",
        "All values are estimated in INR and can vary by booking date and availability.",
    ]

    return {
        "traveler_count": travelers,
        "trip_days": days,
        "expense_breakdown": breakdown,
        "subtotal_expense_inr": int(subtotal),
        "contingency_expense_inr": int(contingency),
        "estimated_total_expense_inr": int(grand_total),
        "expense_assumptions": assumptions,
    }


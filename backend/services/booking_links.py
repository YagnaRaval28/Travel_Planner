from datetime import datetime
from urllib.parse import quote_plus


def _is_iso_date(value: str) -> bool:
    try:
        datetime.strptime(value, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def _to_skyscanner_date(value: str) -> str:
    if not _is_iso_date(value):
        return ""
    return datetime.strptime(value, "%Y-%m-%d").strftime("%y%m%d")


def _to_mmt_date(value: str) -> str:
    if not _is_iso_date(value):
        return ""
    return datetime.strptime(value, "%Y-%m-%d").strftime("%d/%m/%Y")


def _extract_travelers_from_query(query: str) -> int:
    text = (query or "").lower()
    import re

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
    return 1


def build_flight_booking_links(
    departure_city_code: str,
    arrive_city_code: str,
    outbound_date: str,
    return_date: str,
    query: str | None = None,
) -> list[dict[str, str]]:
    dep = (departure_city_code or "").strip().upper()
    arr = (arrive_city_code or "").strip().upper()
    out_date = (outbound_date or "").strip()
    ret_date = (return_date or "").strip()
    travelers = _extract_travelers_from_query(query or "")
    adults = max(1, min(travelers, 9))

    query = f"Flights from {dep} to {arr} on {out_date} return {ret_date}"
    links: list[dict[str, str]] = [
        {
            "label": "Google Flights",
            "url": f"https://www.google.com/travel/flights?q={quote_plus(query)}",
        },
    ]

    if dep and arr and _is_iso_date(out_date) and _is_iso_date(ret_date):
        sky_out = _to_skyscanner_date(out_date)
        sky_ret = _to_skyscanner_date(ret_date)
        mmt_out = _to_mmt_date(out_date)
        mmt_ret = _to_mmt_date(ret_date)

        links.insert(
            0,
            {
                "label": "Google Flights (Direct Route Link)",
                "url": (
                    "https://www.google.com/travel/flights?hl=en#flt="
                    f"{dep}.{arr}.{out_date}*{arr}.{dep}.{ret_date}"
                ),
            },
        )
        links.append(
            {
                "label": "Skyscanner (Direct Route Link)",
                "url": (
                    "https://www.skyscanner.co.in/transport/flights/"
                    f"{dep.lower()}/{arr.lower()}/{sky_out}/{sky_ret}/"
                    f"?adults={adults}&adultsv2={adults}&cabinclass=economy&children=0&infants=0&rtn=1"
                ),
            }
        )
        links.append(
            {
                "label": "MakeMyTrip (Direct Route Link)",
                "url": (
                    "https://www.makemytrip.com/flight/search?"
                    f"itinerary={dep}-{arr}-{mmt_out}_{arr}-{dep}-{mmt_ret}"
                    f"&tripType=R&paxType=A-{adults}_C-0_I-0&cabinClass=E"
                ),
            }
        )
    else:
        links.append(
            {
                "label": "Skyscanner",
                "url": "https://www.skyscanner.co.in/",
            }
        )
        links.append(
            {
                "label": "MakeMyTrip",
                "url": "https://www.makemytrip.com/flights/",
            }
        )

    return links


def build_hotel_booking_links(
    arrive_city: str,
    hotel_type: str | None = None,
    checkin_date: str | None = None,
    checkout_date: str | None = None,
    query: str | None = None,
) -> list[dict[str, str]]:
    city = (arrive_city or "").strip()
    style = (hotel_type or "").strip()
    search_query = f"{style} hotels in {city}".strip() if style else f"Hotels in {city}".strip()
    travelers = _extract_travelers_from_query(query or "")
    adults = max(1, min(travelers, 9))
    booking_url = f"https://www.booking.com/searchresults.html?ss={quote_plus(city)}&group_adults={adults}&no_rooms=1"
    if checkin_date and checkout_date and _is_iso_date(checkin_date) and _is_iso_date(checkout_date):
        booking_url += f"&checkin={checkin_date}&checkout={checkout_date}"

    return [
        {
            "label": "Google Hotels",
            "url": f"https://www.google.com/travel/hotels?q={quote_plus(search_query)}",
        },
        {
            "label": "Booking.com",
            "url": booking_url,
        },
        {
            "label": "MakeMyTrip Hotels",
            "url": f"https://www.makemytrip.com/hotels/hotel-listing/?keyword={quote_plus(city)}",
        },
        {
            "label": "Hotels.com",
            "url": f"https://www.hotels.com/Hotel-Search?destination={quote_plus(city)}",
        },
    ]

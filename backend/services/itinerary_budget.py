import re
from typing import Any


_BULLET_PREFIX = re.compile(r"^[\-\*\u2022o]+\s*")
_DAY_HEADER_RE = re.compile(r"(?i)^\s*(?:#+\s*)?day\s*(\d+)\b")
_DAY_LINE_RE = re.compile(r"(?i)^day\s*(\d+)\s*[:\-]")
_TOTAL_ESTIMATED_RE = re.compile(
    r"(?i)\btotal\s+estimated\s+(?:trip\s+)?(?:cost|budget)\b"
)
_CURRENCY_PREFIX_RE = re.compile(r"(?i)(?:\u20B9|rs\.?|inr)\s*([0-9][0-9,]*)")
_CURRENCY_SUFFIX_RE = re.compile(r"(?i)([0-9][0-9,]*)\s*(?:inr)\b")
_PLAIN_NUMBER_RE = re.compile(r"([0-9][0-9,]*)")
_STOP_SECTION_RE = re.compile(
    r"(?i)\b(booking\s*&\s*packing\s*checklist|practical\s*tips|final\s*checklist)\b"
)


def _sync_itinerary_totals_in_text(itinerary_text: str, estimated_total_inr: int) -> str:
    text = (itinerary_text or "").strip()
    if not text or estimated_total_inr <= 0:
        return itinerary_text

    total_str = f"{estimated_total_inr:,}"

    # Keep itinerary narrative consistent with app-wide computed total.
    text = re.sub(
        r"(?im)^(\s*Estimated Total Budget\s*\(INR\)\s*:\s*)(?:rs\.?\s*|inr\s*|\u20B9\s*)?[0-9,]+(.*)$",
        rf"\g<1>{total_str}\g<2>",
        text,
    )
    text = re.sub(
        r"(?im)^(\s*Total Estimated Budget\s*:\s*)(?:rs\.?\s*|inr\s*|\u20B9\s*)?[0-9,]+(.*)$",
        rf"\g<1>Rs {total_str}\g<2>",
        text,
    )
    text = re.sub(
        r"(?im)^(\s*Total Estimated Trip Cost\s*:\s*)(?:rs\.?\s*|inr\s*|\u20B9\s*)?[0-9,]+(?:\s*INR)?(.*)$",
        rf"\g<1>{total_str} INR\g<2>",
        text,
    )
    text = re.sub(
        r"(?i)\b(total estimated budget of)\s*[0-9,]+\s*INR\b",
        rf"\1 {total_str} INR",
        text,
    )
    text = re.sub(
        r"(?i)\b(provided total budget of)\s*[0-9,]+\s*INR\b",
        rf"\1 {total_str} INR",
        text,
    )
    return text


def _normalize_line(raw: str) -> str:
    text = (raw or "").strip()
    text = _BULLET_PREFIX.sub("", text)
    return text.strip()


def _to_int(amount: str) -> int:
    return int(amount.replace(",", "").strip())


def _extract_inr_amount(text: str, *, allow_plain_number: bool = False) -> int | None:
    first = _CURRENCY_PREFIX_RE.search(text)
    if first:
        return _to_int(first.group(1))

    second = _CURRENCY_SUFFIX_RE.search(text)
    if second:
        return _to_int(second.group(1))

    if allow_plain_number:
        plain = _PLAIN_NUMBER_RE.search(text)
        if plain:
            return _to_int(plain.group(1))

    return None


def parse_itinerary_budget(itinerary_text: str) -> dict[str, Any]:
    text = (itinerary_text or "").strip()
    if not text:
        return {
            "daily_breakdown": [],
            "subtotal_inr": 0,
            "estimated_total_inr": 0,
            "explicit_total_inr": 0,
            "source": "unavailable",
        }

    daily_totals: dict[int, int] = {}
    current_day: int | None = None
    in_daily_split_block = False
    explicit_total: int | None = None

    for raw_line in text.splitlines():
        line = _normalize_line(raw_line)
        if not line:
            continue

        day_heading = _DAY_HEADER_RE.match(line)
        if day_heading:
            current_day = int(day_heading.group(1))
            in_daily_split_block = False

        lowered = line.lower()
        if "daily spend split" in lowered:
            in_daily_split_block = True
            continue

        if _STOP_SECTION_RE.search(line):
            in_daily_split_block = False

        if _TOTAL_ESTIMATED_RE.search(line):
            total_amount = _extract_inr_amount(line, allow_plain_number=True)
            if total_amount is not None and total_amount > 0:
                explicit_total = total_amount
            continue

        # Format example: "Day 1: Rs 10,000 (...)".
        day_line = _DAY_LINE_RE.match(line)
        if day_line:
            day_index = int(day_line.group(1))
            amount = _extract_inr_amount(line)
            if amount is not None and amount > 0:
                daily_totals[day_index] = amount
            continue

        # Format example inside each day block:
        # "Total: 9,300" under "Daily Spend Split (Est. INR)".
        if in_daily_split_block and "total" in lowered and current_day is not None:
            amount = _extract_inr_amount(line, allow_plain_number=True)
            if amount is not None and amount > 0:
                daily_totals[current_day] = amount
                in_daily_split_block = False

    daily_breakdown = [
        {"category": f"Day {day}", "amount_inr": int(amount)}
        for day, amount in sorted(daily_totals.items())
        if amount > 0
    ]
    subtotal = int(sum(item["amount_inr"] for item in daily_breakdown))
    total = explicit_total if explicit_total and explicit_total > 0 else subtotal

    source = "unavailable"
    if total > 0 and explicit_total:
        source = "itinerary_total_line"
    elif total > 0 and subtotal > 0:
        source = "sum_of_day_totals"

    return {
        "daily_breakdown": daily_breakdown,
        "subtotal_inr": subtotal,
        "estimated_total_inr": int(total),
        "explicit_total_inr": int(explicit_total or 0),
        "source": source,
    }


def apply_itinerary_budget_override(payload: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(payload, dict):
        return payload

    parsed = parse_itinerary_budget(str(payload.get("itinerary_plan", "")))
    parsed_total = int(parsed.get("estimated_total_inr", 0) or 0)
    if parsed_total <= 0:
        return payload

    daily_breakdown = parsed.get("daily_breakdown", [])
    subtotal = int(parsed.get("subtotal_inr", 0) or 0)
    explicit_total = int(parsed.get("explicit_total_inr", 0) or 0)

    if subtotal > 0:
        contingency = max(1, int(round(subtotal * 0.10)))
        itinerary_total = subtotal + contingency
        budget_source = "itinerary_daywise_plus_10pct"
    elif explicit_total > 0:
        itinerary_total = explicit_total
        subtotal = max(0, int(round(itinerary_total / 1.10)))
        contingency = max(0, itinerary_total - subtotal)
        budget_source = "itinerary_total_line_fallback"
    else:
        return payload

    updated = dict(payload)
    if isinstance(daily_breakdown, list) and daily_breakdown:
        updated["expense_breakdown"] = daily_breakdown
    updated["subtotal_expense_inr"] = subtotal
    updated["contingency_expense_inr"] = contingency
    updated["estimated_total_expense_inr"] = itinerary_total
    updated["itinerary_daily_breakdown"] = daily_breakdown
    updated["itinerary_estimated_total_inr"] = itinerary_total
    updated["budget_source"] = budget_source
    updated["itinerary_plan"] = _sync_itinerary_totals_in_text(
        str(updated.get("itinerary_plan", "")),
        itinerary_total,
    )

    assumptions_raw = updated.get("expense_assumptions", [])
    assumptions = (
        [str(item) for item in assumptions_raw if str(item).strip()]
        if isinstance(assumptions_raw, list)
        else []
    )
    source = str(parsed.get("source", "itinerary")).replace("_", " ")
    note = f"Budget synced from itinerary day-wise estimation ({source})."
    if note not in assumptions:
        assumptions.insert(0, note)
    if subtotal > 0:
        rule_note = "Estimated total is calculated as subtotal + 10% contingency."
        if rule_note not in assumptions:
            assumptions.insert(1, rule_note)
    if explicit_total > 0 and subtotal > 0 and explicit_total != itinerary_total:
        mismatch_note = (
            f"Ignored itinerary final total ({explicit_total}) because day-wise subtotal is "
            f"{subtotal}; applied 10% rule instead."
        )
        if mismatch_note not in assumptions:
            assumptions.insert(2, mismatch_note)
    updated["expense_assumptions"] = assumptions

    return updated

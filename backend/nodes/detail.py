from backend.models.state import State
from backend.models.trip_details import TripDetails
from backend.services.llm import llm


def detail_node(state: State) -> State:
    query = state["query"]
    prompt = (
        "Extract trip details from this query. "
        "Return departure city, arrival city, both 3-letter IATA airport codes, "
        "outbound date, return date, and budget type.\n"
        f"Query: {query}"
    )
    extracted = llm.with_structured_output(TripDetails).invoke(prompt)
    return extracted.model_dump()


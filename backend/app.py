from backend.models.state import State
from backend.services.itinerary_budget import apply_itinerary_budget_override
from backend.services.memory_store import MemoryStore
from backend.workflow.graph import build_workflow


memory_store = MemoryStore()


def run_query(query: str) -> State:
    cached = memory_store.get(query)
    if cached is not None:
        return apply_itinerary_budget_override(cached)

    workflow = build_workflow()
    result = workflow.invoke({"query": query})
    if isinstance(result, dict):
        result = apply_itinerary_budget_override(result)
        memory_store.set(query, result)
    return result

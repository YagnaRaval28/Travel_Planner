from backend.app import run_query
from backend.models.state import State


def generate_plan(query: str) -> State:
    return run_query(query)


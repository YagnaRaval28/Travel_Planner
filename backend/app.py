from backend.models.state import State
from backend.workflow.graph import build_workflow


def run_query(query: str) -> State:
    workflow = build_workflow()
    return workflow.invoke({"query": query})


import re

from app.agents.sql_agent.state import SQLAgentState

_PREFIX = re.compile(r"^\s*CLARIFICATION_REQUIRED\s*:?\s*", re.IGNORECASE)


def clarification_node(state: SQLAgentState) -> dict:
    message = _PREFIX.sub("", state["comments"], count=1).strip()

    return {
        "final_answer": message
        or "Could you tell me what you would like to know about the data?"
    }
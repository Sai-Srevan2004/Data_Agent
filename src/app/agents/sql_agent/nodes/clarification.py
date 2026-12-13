import re

from app.agents.sql_agent.state import SQLAgentState

_PREFIX = re.compile(r"^\s*CLARIFICATION_REQUIRED\s*:?\s*", re.IGNORECASE)


def clarification_node(state: SQLAgentState) -> dict:
    clarification = _PREFIX.sub("", state["comments"], count=1).strip()

    return {
        "final_answer": (
            f"I need one clarification before generating SQL: {clarification}"
        )
    }
from app.agents.sql_agent.state import SQLAgentState
from app.agents.sql_agent.conversation import (
    update_conversation_history,
)


def clarification_node(state: SQLAgentState) -> dict:
    clarification = state["comments"].replace(
        "CLARIFICATION_REQUIRED:",
        "",
        1,
    ).strip()

    answer = (
        f"I need one clarification before generating SQL: {clarification}"
    )

    from app.agents.sql_agent.state import SQLAgentState


def clarification_node(state: SQLAgentState) -> dict:
    clarification = state["comments"].replace(
        "CLARIFICATION_REQUIRED:",
        "",
        1,
    ).strip()

    return {
        "final_answer": (
            f"I need one clarification before generating SQL: {clarification}"
        )
    }
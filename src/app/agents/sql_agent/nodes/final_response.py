from app.agents.sql_agent.conversation import (
    update_conversation_history,
)
from app.agents.sql_agent.routers import MAX_RETRIES
from app.agents.sql_agent.state import SQLAgentState


def final_response_node(state: SQLAgentState) -> dict:
    if state["final_answer"].strip():
        answer = state["final_answer"]

    elif state["retry_count"] >= MAX_RETRIES:
        answer = (
            f"I couldn't complete your request after {MAX_RETRIES} SQL "
            "correction attempts. Please try rephrasing your question."
        )

    else:
        answer = (
            "I couldn't safely execute the generated SQL query. "
            "Please try rephrasing your question."
        )

    return {
        "final_answer": answer,
        "messages": update_conversation_history(
            state["messages"],
            state["user_question"],
            answer,
        ),
    }
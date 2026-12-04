

from app.agents.sql_agent.state import SQLAgentState
from app.utils.sql_validator import validate_sql


def sql_validation_node(state: SQLAgentState) -> dict:
    generated_sql = state["generated_sql_query"]

    is_valid, validation_message = validate_sql(generated_sql)

    return {
        "is_safe": "Yes" if is_valid else "No",
        "comments": validation_message,
    }
from app.agents.sql_agent.state import SQLAgentState
from app.utils.sql_validator import validate_sql


def sql_validation_node(state: SQLAgentState) -> dict:
    is_valid, validation_message = validate_sql(state["generated_sql_query"])

    return {
        "is_safe": is_valid,
        "comments": validation_message,
    }
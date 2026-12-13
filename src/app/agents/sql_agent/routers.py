MAX_RETRIES = 2


def route_after_query_curation(state):
    comments = state.get("comments", "").strip().upper()

    if comments.startswith("CLARIFICATION_REQUIRED"):
        return "clarification"

    return "sql_generation"


def route_after_validation(state):
    if state["is_safe"]:
        return "sql_execution"

    if state["retry_count"] < MAX_RETRIES:
        return "sql_correction"

    return "final_response"


def route_after_execution(state):
    execution_result = state.get("sql_query_execution_result") or {}

    if execution_result.get("success"):
        return "result_interpretation"

    if state["retry_count"] < MAX_RETRIES:
        return "sql_correction"

    return "final_response"


def route_after_correction(state):
    if state["generated_sql_query"].strip():
        return "sql_validation"

    return "final_response"
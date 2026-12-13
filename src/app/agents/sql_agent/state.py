from typing import TypedDict, Any


class SQLAgentState(TypedDict):
    messages: list[Any]
    user_question: str
    curated_ques: str
    prompt_query_context: str
    generated_sql_query: str
    is_safe: bool
    comments: str
    sql_query_execution_result: Any
    final_answer: str
    retry_count: int
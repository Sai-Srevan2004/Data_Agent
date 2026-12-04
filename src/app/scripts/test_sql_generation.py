from app.agents.sql_agent.nodes.sql_generation import (
    sql_generation_node,
)
from app.agents.sql_agent.state import SQLAgentState


initial_state: SQLAgentState = {
    "messages": [],
    "user_question": "Which customers have placed more than five orders?",
    "curated_ques": "Find customers who have placed more than five orders.",
    "prompt_query_context": (
        "Identify customers and count their orders. "
        "Return only customers whose order count is greater than five."
    ),
    "generated_sql_query": "",
    "is_safe": "No",
    "comments": "",
    "sql_query_execution_result": [],
    "final_answer": "",
    "retry_count": 0,
}

result = sql_generation_node(initial_state)

print("\n--- SQL GENERATION RESULT ---")
print(result["generated_sql_query"])
print("\nComments:", result["comments"])
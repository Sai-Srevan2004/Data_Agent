from app.agents.sql_agent.nodes.result_interpretation import (
    result_interpretation_node,
)
from app.agents.sql_agent.state import SQLAgentState


initial_state: SQLAgentState = {
    "messages": [],
    "user_question": "Show the first three customers.",
    "curated_ques": "Show the first three customers.",
    "prompt_query_context": "",
    "generated_sql_query": (
        "SELECT customer_id, first_name, last_name "
        "FROM customers LIMIT 3"
    ),
    "is_safe": "Yes",
    "comments": "",
    "sql_query_execution_result": {
        "success": True,
        "columns": ["customer_id", "first_name", "last_name"],
        "rows": [
            {
                "customer_id": 1,
                "first_name": "Rahul",
                "last_name": "Sharma",
            },
            {
                "customer_id": 2,
                "first_name": "Priya",
                "last_name": "Reddy",
            },
            {
                "customer_id": 3,
                "first_name": "Arjun",
                "last_name": "Kumar",
            },
        ],
        "row_count": 3,
        "truncated": False,
    },
    "final_answer": "",
    "retry_count": 0,
}

result = result_interpretation_node(initial_state)

print("\n--- RESULT INTERPRETATION ---")
print(result["final_answer"])
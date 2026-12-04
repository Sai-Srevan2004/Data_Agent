from app.agents.sql_agent.nodes.sql_correction import sql_correction_node
from app.agents.sql_agent.state import SQLAgentState


initial_state: SQLAgentState = {
    "messages": [],
    "user_question": "Show customers with their order counts.",
    "curated_ques": "Show each customer's name and total number of orders.",
    "prompt_query_context": "Join customers and orders using customer_id.",
    "generated_sql_query": """
        SELECT customer_name, COUNT(*)
        FROM customers
        JOIN orders ON customers.id = orders.customer_id
        GROUP BY customer_name
    """,
    "is_safe": "Yes",
    "comments": "",
    "sql_query_execution_result": {
        "success": False,
        "error": "Unknown column 'customers.id' in 'on clause'",
    },
    "final_answer": "",
    "retry_count": 0,
}

result = sql_correction_node(initial_state)

print("\n--- SQL CORRECTION RESULT ---")
print("Corrected SQL:", result.get("generated_sql_query"))
print("Retry Count:", result.get("retry_count"))
print("Safety Status:", result.get("is_safe"))
print("Comments:", result.get("comments"))
from app.agents.sql_agent.nodes.query_curation import query_curation_node
from app.agents.sql_agent.state import SQLAgentState


initial_state: SQLAgentState = {
    "messages": [],
    "user_question": "Which customers have placed more than five orders?",
    "curated_ques": "",
    "prompt_query_context": "",
    "generated_sql_query": "",
    "is_safe": "No",
    "comments": "",
    "sql_query_execution_result": [],
    "final_answer": "",
    "retry_count": 0,
}

result = query_curation_node(initial_state)

print("\n--- QUERY CURATION RESULT ---")
print("Curated Question:", result["curated_ques"])
print("Prompt Context:", result["prompt_query_context"])
print("Comments:", result["comments"])
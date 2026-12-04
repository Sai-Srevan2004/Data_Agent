from app.agents.sql_agent.graph import sql_agent
from app.agents.sql_agent.state import SQLAgentState


initial_state: SQLAgentState = {
    "messages": [],
    "user_question": "Which customers have placed more than five orders?",
    "curated_ques": "",
    "prompt_query_context": "",
    "generated_sql_query": "",
    "is_safe": "No",
    "comments": "",
    "sql_query_execution_result": {},
    "final_answer": "",
    "retry_count": 0,
}

result = sql_agent.invoke(initial_state)

print("\n========== SQL AGENT RESPONSE ==========")

print("\nOriginal Question:")
print(result["user_question"])

print("\nCurated Question:")
print(result["curated_ques"])

print("\nGenerated SQL:")
print(result["generated_sql_query"])

print("\nSafety Status:")
print(result["is_safe"])

print("\nExecution Result:")
print(result["sql_query_execution_result"])

print("\nRetry Count:")
print(result["retry_count"])

print("\nFinal Answer:")
print(result["final_answer"])
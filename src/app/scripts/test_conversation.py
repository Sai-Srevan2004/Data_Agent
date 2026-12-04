from app.utils.agent_runner import run_sql_agent


THREAD_ID = "conversation_001"


# First question
result1 = run_sql_agent(
    "Which customers have placed more than five orders?",
    THREAD_ID,
)

print("\n--- FIRST RESPONSE ---")
print(result1["final_answer"])


# Follow-up question
result2 = run_sql_agent(
    "What are their names and email addresses?",
    THREAD_ID,
)

print("\n--- SECOND RESPONSE ---")
print(result2["final_answer"])


# Inspect conversation history
print("\n--- CONVERSATION HISTORY ---")

for message in result2["messages"]:
    print(type(message).__name__, ":", message.content)
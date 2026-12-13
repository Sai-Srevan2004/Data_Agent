from langchain_core.messages import HumanMessage, AIMessage

# 4 question/answer turns. Keeps prompts small and state from growing forever.
MAX_HISTORY_MESSAGES = 8


def trim_history(messages: list) -> list:
    return messages[-MAX_HISTORY_MESSAGES:]


def update_conversation_history(
    messages: list,
    user_question: str,
    final_answer: str,
) -> list:
    return trim_history(
        [
            *messages,
            HumanMessage(content=user_question),
            AIMessage(content=final_answer),
        ]
    )
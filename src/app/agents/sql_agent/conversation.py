from langchain_core.messages import HumanMessage, AIMessage


def update_conversation_history(
    messages: list,
    user_question: str,
    final_answer: str,
) -> list:
    return [
        *messages,
        HumanMessage(content=user_question),
        AIMessage(content=final_answer),
    ]
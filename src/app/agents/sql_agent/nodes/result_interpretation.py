from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate

from app.agents.sql_agent.state import SQLAgentState
from app.prompts.result_interpretation import (
    RESULT_INTERPRETATION_PROMPT,
)
from app.utils.llm import get_llm
from app.agents.sql_agent.conversation import (
    update_conversation_history,
)


def result_interpretation_node(state: SQLAgentState) -> dict:
    execution_result = state["sql_query_execution_result"]

    if not execution_result or not execution_result.get("success"):
        return {
            "final_answer": (
                "I couldn't retrieve the requested data because "
                "the SQL query did not execute successfully."
            )
        }

    prompt = ChatPromptTemplate.from_template(
        RESULT_INTERPRETATION_PROMPT
    )

    chain = prompt | get_llm() | StrOutputParser()

    answer = chain.invoke(
        {
            "question": state["user_question"],
            "sql_query": state["generated_sql_query"],
            "execution_result": execution_result,
        }
    )

    return {"final_answer": answer.strip()}
import json

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate

from app.agents.sql_agent.state import SQLAgentState
from app.prompts.result_interpretation import (
    RESULT_INTERPRETATION_PROMPT,
)
from app.utils.llm import get_llm

# Only this many rows are sent to the LLM (keeps prompts within token limits).
MAX_ROWS_FOR_LLM = 50


def result_interpretation_node(state: SQLAgentState) -> dict:
    execution_result = state["sql_query_execution_result"]

    if not execution_result or not execution_result.get("success"):
        return {
            "final_answer": (
                "I couldn't retrieve the requested data because "
                "the SQL query did not execute successfully."
            )
        }

    all_rows = execution_result["rows"]
    shown_rows = all_rows[:MAX_ROWS_FOR_LLM]

    result_for_llm = {
        **execution_result,
        "rows": shown_rows,
        "rows_shown": len(shown_rows),
        "more_rows_not_shown": len(all_rows) > len(shown_rows),
    }

    prompt = ChatPromptTemplate.from_template(
        RESULT_INTERPRETATION_PROMPT
    )

    chain = prompt | get_llm() | StrOutputParser()

    answer = chain.invoke(
        {
            "question": state["user_question"],
            "sql_query": state["generated_sql_query"],
            # default=str turns Decimal / date / datetime into clean strings
            "execution_result": json.dumps(
                result_for_llm, default=str, ensure_ascii=False
            ),
        }
    )

    return {"final_answer": answer.strip()}
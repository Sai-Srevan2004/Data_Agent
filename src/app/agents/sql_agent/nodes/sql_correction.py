from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate

from app.agents.sql_agent.routers import MAX_RETRIES
from app.agents.sql_agent.state import SQLAgentState
from app.database.schema_inspector import get_schema_prompt
from app.prompts.sql_correction import SQL_CORRECTION_PROMPT
from app.utils.llm import get_llm
from app.utils.sql_utils import clean_sql_output


def sql_correction_node(state: SQLAgentState) -> dict:
    if state["retry_count"] >= MAX_RETRIES:
        return {
            "generated_sql_query": "",
            "comments": (
                f"SQL correction stopped. Maximum of {MAX_RETRIES} "
                "correction attempts reached."
            ),
        }

    execution_result = state.get("sql_query_execution_result") or {}

    # Execution failure -> database error. Validation failure -> the
    # validator's message, which is stored in "comments".
    error = execution_result.get("error") or state["comments"] or "Unknown error"

    prompt = ChatPromptTemplate.from_template(
        SQL_CORRECTION_PROMPT
    )

    chain = prompt | get_llm() | StrOutputParser()

    corrected_sql = clean_sql_output(
        chain.invoke(
            {
                "schema": get_schema_prompt(),
                "question": state["curated_ques"],
                "context": state["prompt_query_context"],
                "failed_sql": state["generated_sql_query"],
                "error": error,
            }
        )
    )

    if not corrected_sql:
        return {
            "generated_sql_query": "",
            "retry_count": state["retry_count"] + 1,
            "comments": "SQL correction failed: LLM returned an empty query.",
        }

    return {
        "generated_sql_query": corrected_sql,
        "retry_count": state["retry_count"] + 1,
        "is_safe": False,
        "sql_query_execution_result": {},
        "comments": "SQL corrected. Revalidation is required before execution.",
    }
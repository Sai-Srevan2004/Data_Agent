from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate

from app.agents.sql_agent.state import SQLAgentState
from app.database.schema_inspector import (
    get_database_schema,
    format_schema_for_prompt,
)
from app.prompts.sql_correction import SQL_CORRECTION_PROMPT
from app.utils.llm import get_llm


MAX_RETRIES = 2


def sql_correction_node(state: SQLAgentState) -> dict:
    execution_result = state["sql_query_execution_result"]

    if execution_result.get("success"):
        return {
            "comments": "SQL execution succeeded. Correction is not required."
        }

    if state["retry_count"] >= MAX_RETRIES:
        return {
            "comments": (
                f"SQL correction stopped. Maximum of {MAX_RETRIES} "
                "correction attempts reached. "
                f"Last error: {execution_result.get('error', 'Unknown error')}"
            )
        }

    schema = get_database_schema()
    schema_context = format_schema_for_prompt(schema)

    prompt = ChatPromptTemplate.from_template(
        SQL_CORRECTION_PROMPT
    )

    chain = prompt | get_llm() | StrOutputParser()

    corrected_sql = chain.invoke(
        {
            "schema": schema_context,
            "question": state["curated_ques"],
            "context": state["prompt_query_context"],
            "failed_sql": state["generated_sql_query"],
            "error": execution_result.get("error", "Unknown error"),
        }
    ).strip()

    if corrected_sql.startswith("```"):
        lines = corrected_sql.splitlines()

        if lines[-1].strip() == "```":
            corrected_sql = "\n".join(lines[1:-1]).strip()

    if not corrected_sql:
        return {
            "retry_count": state["retry_count"] + 1,
            "comments": "SQL correction failed: LLM returned an empty query.",
        }

    return {
        "generated_sql_query": corrected_sql,
        "retry_count": state["retry_count"] + 1,
        "is_safe": "No",
        "sql_query_execution_result": {},
        "comments": "SQL corrected. Revalidation is required before execution.",
    }
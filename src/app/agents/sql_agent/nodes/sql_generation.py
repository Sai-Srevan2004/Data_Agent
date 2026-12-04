from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate

from app.agents.sql_agent.state import SQLAgentState
from app.database.schema_inspector import (
    get_database_schema,
    format_schema_for_prompt,
)
from app.prompts.sql_generation import SQL_GENERATION_PROMPT
from app.utils.llm import get_llm


def sql_generation_node(state: SQLAgentState) -> dict:
    if not state["curated_ques"].strip():
        return {
            "generated_sql_query": "",
            "comments": "SQL generation skipped: curated question is empty.",
        }

    schema = get_database_schema()
    schema_context = format_schema_for_prompt(schema)

    prompt = ChatPromptTemplate.from_template(
        SQL_GENERATION_PROMPT
    )

    chain = prompt | get_llm() | StrOutputParser()

    generated_sql = chain.invoke(
        {
            "schema": schema_context,
            "question": state["curated_ques"],
            "context": state["prompt_query_context"],
        }
    )

    generated_sql = generated_sql.strip()

    if generated_sql.startswith("```"):
        lines = generated_sql.splitlines()

        if lines[-1].strip() == "```":
            generated_sql = "\n".join(lines[1:-1]).strip()

    return {
        "generated_sql_query": generated_sql,
        "comments": "SQL generated successfully.",
    }
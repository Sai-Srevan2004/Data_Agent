from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate

from app.agents.sql_agent.state import SQLAgentState
from app.database.schema_inspector import get_schema_prompt
from app.prompts.sql_generation import SQL_GENERATION_PROMPT
from app.utils.llm import get_llm
from app.utils.sql_utils import clean_sql_output


def sql_generation_node(state: SQLAgentState) -> dict:
    if not state["curated_ques"].strip():
        return {
            "generated_sql_query": "",
            "comments": "SQL generation skipped: curated question is empty.",
        }

    prompt = ChatPromptTemplate.from_template(
        SQL_GENERATION_PROMPT
    )

    chain = prompt | get_llm() | StrOutputParser()

    generated_sql = chain.invoke(
        {
            "schema": get_schema_prompt(),
            "question": state["curated_ques"],
            "context": state["prompt_query_context"],
        }
    )

    return {
        "generated_sql_query": clean_sql_output(generated_sql),
        "comments": "SQL generated successfully.",
    }
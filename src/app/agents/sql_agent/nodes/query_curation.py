from langchain_core.prompts import (
    ChatPromptTemplate,
    MessagesPlaceholder,
)

from app.agents.sql_agent.conversation import trim_history
from app.agents.sql_agent.query_models import QueryCurationResult
from app.agents.sql_agent.state import SQLAgentState
from app.prompts.query_curation import QUERY_CURATION_PROMPT
from app.utils.llm import get_llm

FALLBACK_REPLY = (
    "I can answer questions about the data in the database. "
    "What would you like to know?"
)


def query_curation_node(state: SQLAgentState) -> dict:
    if not state["user_question"].strip():
        return {
            "curated_ques": "",
            "prompt_query_context": "",
            "comments": "CLARIFICATION_REQUIRED: User question is empty.",
        }

    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", QUERY_CURATION_PROMPT),
            MessagesPlaceholder(
                variable_name="chat_history",
                optional=True,
            ),
            ("human", "LATEST USER QUESTION:\n{user_question}"),
        ]
    )

    structured_llm = get_llm().with_structured_output(
        QueryCurationResult
    )

    chain = prompt | structured_llm

    try:
        result = chain.invoke(
            {
                "chat_history": trim_history(state["messages"]),
                "user_question": state["user_question"],
            }
        )
    except Exception as error:
        # Models sometimes answer in plain text instead of calling the output
        # tool (Groq returns "tool_use_failed"). Treat that as "no database
        # question yet". Any other error (rate limit, network) is re-raised.
        if "tool_use_failed" not in str(error):
            raise

        return {
            "curated_ques": "",
            "prompt_query_context": "",
            "comments": f"CLARIFICATION_REQUIRED: {FALLBACK_REPLY}",
        }

    return {
        "curated_ques": result.curated_ques,
        "prompt_query_context": result.prompt_query_context,
        "comments": result.comments,
    }
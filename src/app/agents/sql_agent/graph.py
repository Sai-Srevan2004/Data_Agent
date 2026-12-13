from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver

from app.agents.sql_agent.state import SQLAgentState

from app.agents.sql_agent.nodes.query_curation import (
    query_curation_node,
)
from app.agents.sql_agent.nodes.sql_generation import (
    sql_generation_node,
)
from app.agents.sql_agent.nodes.sql_validation import (
    sql_validation_node,
)
from app.agents.sql_agent.nodes.sql_execution import (
    sql_execution_node,
)
from app.agents.sql_agent.nodes.sql_correction import (
    sql_correction_node,
)
from app.agents.sql_agent.nodes.result_interpretation import (
    result_interpretation_node,
)
from app.agents.sql_agent.nodes.clarification import (
    clarification_node,
)
from app.agents.sql_agent.nodes.final_response import (
    final_response_node,
)

from app.agents.sql_agent.routers import (
    route_after_query_curation,
    route_after_validation,
    route_after_execution,
    route_after_correction,
)


def build_sql_agent():
    graph = StateGraph(SQLAgentState)

    # Register nodes
    graph.add_node("query_curation", query_curation_node)
    graph.add_node("sql_generation", sql_generation_node)
    graph.add_node("sql_validation", sql_validation_node)
    graph.add_node("sql_execution", sql_execution_node)
    graph.add_node("sql_correction", sql_correction_node)
    graph.add_node("result_interpretation", result_interpretation_node)
    graph.add_node("clarification", clarification_node)
    graph.add_node("final_response", final_response_node)

    # Starting point
    graph.add_edge(START, "query_curation")

    # Query curation routing
    graph.add_conditional_edges(
        "query_curation",
        route_after_query_curation,
        {
            "clarification": "clarification",
            "sql_generation": "sql_generation",
        },
    )

    # SQL generation and validation
    graph.add_edge("sql_generation", "sql_validation")

    graph.add_conditional_edges(
        "sql_validation",
        route_after_validation,
        {
            "sql_execution": "sql_execution",
            "sql_correction": "sql_correction",
            "final_response": "final_response",
        },
    )

    # SQL execution routing
    graph.add_conditional_edges(
        "sql_execution",
        route_after_execution,
        {
            "result_interpretation": "result_interpretation",
            "sql_correction": "sql_correction",
            "final_response": "final_response",
        },
    )

    # Corrected SQL must be validated again
    graph.add_conditional_edges(
        "sql_correction",
        route_after_correction,
        {
            "sql_validation": "sql_validation",
            "final_response": "final_response",
        },
    )

    # Every path ends in final_response, which saves the turn to history
    graph.add_edge("result_interpretation", "final_response")
    graph.add_edge("clarification", "final_response")
    graph.add_edge("final_response", END)

    memory = MemorySaver()

    return graph.compile(checkpointer=memory)


sql_agent = build_sql_agent()
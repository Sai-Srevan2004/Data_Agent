from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.agents.sql_agent.state import SQLAgentState
from app.database.connection import get_engine


MAX_ROWS = 1000


def sql_execution_node(state: SQLAgentState) -> dict:
    if state["is_safe"] != "Yes":
        return {
            "sql_query_execution_result": {
                "success": False,
                "error": "SQL execution blocked because the query was not marked safe.",
            },
            "comments": "SQL execution blocked: query is not safe.",
        }

    sql_query = state["generated_sql_query"].strip()

    if not sql_query:
        return {
            "sql_query_execution_result": {
                "success": False,
                "error": "SQL query is empty.",
            },
            "comments": "SQL execution failed: empty query.",
        }

    try:
        engine = get_engine()

        with engine.connect() as connection:
            result = connection.execute(text(sql_query))

            rows = result.mappings().fetchmany(MAX_ROWS + 1)

            truncated = len(rows) > MAX_ROWS
            rows = rows[:MAX_ROWS]

            columns = list(result.keys())

            result_data = {
                "success": True,
                "columns": columns,
                "rows": [dict(row) for row in rows],
                "row_count": len(rows),
                "truncated": truncated,
            }

        return {
            "sql_query_execution_result": result_data,
            "comments": (
                "SQL executed successfully. Result was limited to 1000 rows."
                if truncated
                else "SQL executed successfully."
            ),
        }

    except SQLAlchemyError as error:
        return {
            "sql_query_execution_result": {
                "success": False,
                "error": str(error),
            },
            "comments": "SQL execution failed. Database error captured for correction.",
        }
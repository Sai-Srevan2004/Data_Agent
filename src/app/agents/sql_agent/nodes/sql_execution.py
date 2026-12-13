from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlglot.errors import SqlglotError

from app.agents.sql_agent.state import SQLAgentState
from app.database.connection import get_engine
from app.utils.sql_utils import apply_row_limit


MAX_ROWS = 1000


def sql_execution_node(state: SQLAgentState) -> dict:
    if not state["is_safe"]:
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
        # The limit is part of the SQL, so MySQL never sends more than
        # MAX_ROWS + 1 rows to the app.
        limited_sql = apply_row_limit(sql_query, MAX_ROWS)

        with get_engine().connect() as connection:
            # text() treats ":name" as a bind parameter; escape colons so
            # literals like '12:30' are sent exactly as written.
            result = connection.execute(text(limited_sql.replace(":", "\\:")))
            rows = result.mappings().fetchall()
            columns = list(result.keys())

        truncated = len(rows) > MAX_ROWS
        rows = rows[:MAX_ROWS]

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
                f"SQL executed successfully. Result was limited to {MAX_ROWS} rows."
                if truncated
                else "SQL executed successfully."
            ),
        }

    except (SQLAlchemyError, SqlglotError) as error:
        # Use the driver's own message (without SQLAlchemy's extra noise).
        message = str(getattr(error, "orig", None) or error)

        return {
            "sql_query_execution_result": {
                "success": False,
                "error": message,
            },
            "comments": "SQL execution failed. Database error captured for correction.",
        }
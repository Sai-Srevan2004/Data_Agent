import re

import sqlglot
from sqlglot import exp

_FENCE = re.compile(r"```(?:sql)?\s*(.*?)```", re.DOTALL | re.IGNORECASE)


def clean_sql_output(text: str) -> str:
    """Extract the SQL from an LLM reply (handles ```sql fences and extra prose)."""
    text = text.strip()

    match = _FENCE.search(text)
    if match:
        text = match.group(1).strip()

    return text.rstrip(";").strip()


def apply_row_limit(sql: str, max_rows: int) -> str:
    """
    Make sure the query returns at most max_rows + 1 rows (the extra row lets
    the caller detect truncation). A smaller LIMIT written by the model is kept.
    """
    statement = sqlglot.parse_one(sql, read="mysql")

    limit_node = statement.args.get("limit")
    if limit_node is not None:
        value = limit_node.args.get("expression")
        if (
            isinstance(value, exp.Literal)
            and value.is_int
            and int(value.this) <= max_rows
        ):
            return sql

    return statement.limit(max_rows + 1).sql(dialect="mysql")
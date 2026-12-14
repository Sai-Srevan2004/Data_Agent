import sqlglot
from sqlglot import exp
from sqlglot.errors import OptimizeError, ParseError
from sqlglot.optimizer.qualify import qualify

from app.config.settings import get_settings
from app.database.schema_inspector import get_cached_schema

DIALECT = "mysql"

# Functions that can sleep, read files, take locks or otherwise misbehave.
FORBIDDEN_FUNCTIONS = {
    "sleep",
    "benchmark",
    "load_file",
    "get_lock",
    "release_lock",
    "release_all_locks",
    "is_free_lock",
    "is_used_lock",
}


def _function_name(node: exp.Func) -> str:
    if isinstance(node, exp.Anonymous):
        return node.name.lower()
    return node.sql_name().lower()


def validate_sql(sql_query: str) -> tuple[bool, str]:
    if not sql_query or not sql_query.strip():
        return False, "SQL query is empty."

    try:
        settings = get_settings()
        database_name = settings.DB_NAME.lower()

        statements = [
            s for s in sqlglot.parse(sql_query, read=DIALECT) if s is not None
        ]

        # Only one SQL statement is permitted.
        if len(statements) != 1:
            return False, "Only one SQL statement is allowed."

        statement = statements[0]

        # Only SELECT-based queries are permitted.
        if not isinstance(statement, exp.Query):
            return False, "Only SELECT queries are allowed."

        # Reject potentially unsafe SELECT constructs.
        if statement.find(exp.Into):
            return False, "SELECT INTO operations are not allowed."

        if statement.find(exp.Lock):
            return False, "Locking SELECT queries are not allowed."

        # Reject dangerous MySQL functions.
        for function in statement.find_all(exp.Func):
            name = _function_name(function)
            if name in FORBIDDEN_FUNCTIONS:
                return False, f"Prohibited SQL function: {name}"

        # A bare * would return excluded columns, because the original query
        # (not the validated copy) is what runs. COUNT(*) is still fine.
        if settings.SCHEMA_EXCLUDE_COLUMNS:
            for star in statement.find_all(exp.Star):
                if not isinstance(star.parent, exp.Count):
                    return False, (
                        "SELECT * is not allowed. "
                        "List the needed columns explicitly."
                    )

        # Real tables/views the agent may see (already filtered by the
        # exclude lists, so excluded tables and columns are rejected here too).
        database_schema = get_cached_schema()

        allowed_schema = {
            table_name: {
                column["name"]: str(column["type"]) for column in details["columns"]
            }
            for table_name, details in database_schema.items()
        }
        allowed_tables = {table.lower() for table in allowed_schema}

        cte_names = {cte.alias_or_name.lower() for cte in statement.find_all(exp.CTE)}

        # Check every referenced table.
        for table in statement.find_all(exp.Table):
            if table.catalog:
                return False, "Cross-catalog queries are not allowed."

            if table.db and table.db.lower() != database_name:
                return False, f"Access to database '{table.db}' is not allowed."

            table_name = table.name.lower()

            if not table.db and table_name in cte_names:
                continue

            if table_name not in allowed_tables:
                return False, f"Unknown table: {table.name}"

        # Validate every column against the real schema.
        qualify(
            statement.copy(),
            dialect=DIALECT,
            db=database_name,
            schema={database_name: allowed_schema},
            validate_qualify_columns=True,
        )

        return True, "SQL passed safety validation."

    except ParseError:
        return False, "SQL syntax parsing failed."

    except OptimizeError as error:
        return False, f"Schema validation failed: {error}"

    except Exception as error:
        return False, f"SQL validation failed: {error}"
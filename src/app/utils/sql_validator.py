import sqlglot
from sqlglot import exp
from sqlglot.errors import OptimizeError, ParseError
from sqlglot.optimizer.qualify import qualify

from app.config.settings import get_settings
from app.database.connection import get_dialect
from app.database.schema_inspector import get_cached_schema

# Our dialect name -> sqlglot dialect name
SQLGLOT_DIALECTS = {
    "mysql": "mysql",
    "postgresql": "postgres",
}

# Functions that can sleep, read files, take locks, reach other servers or change settings.
FORBIDDEN_FUNCTIONS = {
    # MySQL 
    "sleep", "benchmark", "load_file", "get_lock", "release_lock",
    "release_all_locks", "is_free_lock", "is_used_lock",
    # PostgreSQL
    "pg_sleep", "pg_sleep_for", "pg_sleep_until", "pg_read_file",
    "pg_read_binary_file", "pg_ls_dir", "pg_stat_file", "pg_terminate_backend",
    "pg_cancel_backend", "pg_reload_conf", "set_config", "lo_import",
    "lo_export", "lo_get", "dblink", "dblink_exec", "query_to_xml",
    "pg_advisory_lock", "pg_advisory_xact_lock",
}


def _namespace(dialect: str) -> str:
    """The one database (MySQL) or schema (PostgreSQL) the agent may query."""
    settings = get_settings()
    if dialect == "mysql":
        return settings.DB_NAME.lower()
    return (settings.DB_SCHEMA or "public").lower()


def _function_name(node: exp.Func) -> str:
    if isinstance(node, exp.Anonymous):
        return node.name.lower()
    return node.sql_name().lower()


def validate_sql(sql_query: str) -> tuple[bool, str]:
    if not sql_query or not sql_query.strip():
        return False, "SQL query is empty."

    try:
        dialect = get_dialect()
        sg_dialect = SQLGLOT_DIALECTS[dialect]
        namespace = _namespace(dialect)

        statements = [
            s for s in sqlglot.parse(sql_query, read=sg_dialect) if s is not None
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

        # Reject dangerous functions.
        for function in statement.find_all(exp.Func):
            name = _function_name(function)
            if name in FORBIDDEN_FUNCTIONS:
                return False, f"Prohibited SQL function: {name}"

        # Real tables/views the agent may see (already filtered by the
        # exclude list, so excluded tables are rejected here too).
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
                return False, "Cross-database queries are not allowed."

            if table.db and table.db.lower() != namespace:
                return False, f"Access to '{table.db}' is not allowed."

            table_name = table.name.lower()

            if not table.db and table_name in cte_names:
                continue

            if table_name not in allowed_tables:
                return False, f"Unknown table: {table.name}"

        # Validate every column against the real schema.
        qualify(
            statement.copy(),
            dialect=sg_dialect,
            db=namespace,
            schema={namespace: allowed_schema},
            validate_qualify_columns=True,
        )

        return True, "SQL passed safety validation."

    except ParseError:
        return False, "SQL syntax parsing failed."

    except OptimizeError as error:
        return False, f"Schema validation failed: {error}"

    except Exception as error:
        return False, f"SQL validation failed: {error}"
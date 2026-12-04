import sqlglot
from sqlglot import exp
from sqlglot.errors import OptimizeError, ParseError
from sqlglot.optimizer.qualify import qualify

from app.config.settings import get_settings
from app.database.schema_inspector import get_database_schema


def validate_sql(sql_query: str) -> tuple[bool, str]:
    if not sql_query or not sql_query.strip():
        return False, "SQL query is empty."

    try:
        statements = sqlglot.parse(sql_query, read="mysql")

        # Only one SQL statement is permitted.
        if len(statements) != 1 or statements[0] is None:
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
        forbidden_functions = {
            "sleep",
            "benchmark",
            "load_file",
            "get_lock",
            "release_lock",
            "release_all_locks",
        }

        for function in statement.find_all(exp.Anonymous):
            if function.name.lower() in forbidden_functions:
                return False, (
                    f"Prohibited SQL function: {function.name}"
                )

        # Retrieve the actual database schema.
        database_schema = get_database_schema()

        allowed_schema = {
            table_name: {
                column["name"]: str(column["type"])
                for column in details["columns"]
            }
            for table_name, details in database_schema.items()
        }

        allowed_tables = {
            table.lower() for table in allowed_schema
        }

        # Check every referenced physical table.
        cte_names = {
            cte.alias_or_name.lower()
            for cte in statement.find_all(exp.CTE)
        }

        settings = get_settings()
        database_name = settings.DB_NAME.lower()

        for table in statement.find_all(exp.Table):
            table_name = table.name.lower()

            if table_name in cte_names:
                continue

            if table_name not in allowed_tables:
                return False, f"Unknown table: {table.name}"

            # Reject references to another database.
            if table.db and table.db.lower() != database_name:
                return False, (
                    f"Access to database '{table.db}' is not allowed."
                )

            if table.catalog:
                return False, "Cross-catalog queries are not allowed."

        # Build schema in the format SQLGlot expects.
        sqlglot_schema = {
            table: columns
            for table, columns in allowed_schema.items()
        }

        # Validate and qualify columns using the actual schema.
        qualify(
            statement.copy(),
            dialect="mysql",
            schema=sqlglot_schema,
            validate_qualify_columns=True,
        )

        return True, "SQL passed safety validation."

    except ParseError:
        return False, "SQL syntax parsing failed."

    except OptimizeError as error:
        return False, f"Schema validation failed: {error}"

    except Exception as error:
        return False, f"SQL validation failed: {error}"

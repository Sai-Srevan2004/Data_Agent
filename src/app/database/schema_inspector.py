from sqlalchemy import inspect

from app.database.connection import get_engine


def get_database_schema() -> dict:
    """
    Dynamically inspect the connected database.

    Returns table names, columns, primary keys, and foreign keys.
    Does not retrieve actual table records.
    """
    engine = get_engine()
    inspector = inspect(engine)

    schema = {}

    table_names = inspector.get_table_names()

    for table_name in table_names:
        columns = inspector.get_columns(table_name)
        primary_key = inspector.get_pk_constraint(table_name)
        foreign_keys = inspector.get_foreign_keys(table_name)

        schema[table_name] = {
            "columns": [
                {
                    "name": column["name"],
                    "type": str(column["type"]),
                    "nullable": column["nullable"],
                    "default": str(column["default"])
                    if column["default"] is not None
                    else None,
                }
                for column in columns
            ],
            "primary_key": primary_key.get("constrained_columns", []),
            "foreign_keys": [
                {
                    "columns": fk.get("constrained_columns", []),
                    "referenced_table": fk.get("referred_table"),
                    "referenced_columns": fk.get("referred_columns", []),
                }
                for fk in foreign_keys
            ],
        }

    return schema


def format_schema_for_prompt(schema: dict) -> str:
    """
    Convert the discovered schema into readable text.
    This format can later be supplied to the SQL-generation LLM.
    """
    schema_text = []

    for table_name, details in schema.items():
        schema_text.append(f"Table: {table_name}")

        for column in details["columns"]:
            nullable = "NULL" if column["nullable"] else "NOT NULL"
            schema_text.append(
                f"  - {column['name']} ({column['type']}, {nullable})"
            )

        if details["primary_key"]:
            schema_text.append(
                f"  Primary Key: {', '.join(details['primary_key'])}"
            )

        for fk in details["foreign_keys"]:
            local_columns = ", ".join(fk["columns"])
            referenced_columns = ", ".join(fk["referenced_columns"])

            schema_text.append(
                f"  Foreign Key: {local_columns} -> "
                f"{fk['referenced_table']}({referenced_columns})"
            )

        schema_text.append("")

    return "\n".join(schema_text)
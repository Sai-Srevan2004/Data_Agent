from functools import lru_cache

from sqlalchemy import inspect

from app.config.settings import get_settings
from app.database.connection import get_engine


def _describe(inspector, name: str, kind: str, excluded_columns: set[str]) -> dict:
    # Secure columns are dropped here, so the LLM never sees them and the
    # validator treats them as non-existent.
    columns = [
        column
        for column in inspector.get_columns(name)
        if f"{name}.{column['name']}".lower() not in excluded_columns
    ]

    primary_key: list = []
    foreign_keys: list = []
    if kind == "table":
        primary_key = inspector.get_pk_constraint(name).get("constrained_columns", [])
        foreign_keys = inspector.get_foreign_keys(name)

    return {
        "type": kind,
        "columns": [
            {
                "name": column["name"],
                "type": str(column["type"]),
                "nullable": column.get("nullable", True),
                "default": str(column["default"])
                if column.get("default") is not None
                else None,
                "comment": column.get("comment"),
            }
            for column in columns
        ],
        "primary_key": primary_key,
        "foreign_keys": [
            {
                "columns": fk.get("constrained_columns", []),
                "referenced_table": fk.get("referred_table"),
                "referenced_columns": fk.get("referred_columns", []),
            }
            for fk in foreign_keys
        ],
    }


def get_database_schema() -> dict:
    settings = get_settings()
    inspector = inspect(get_engine())
    excluded_tables = {name.lower() for name in settings.SCHEMA_EXCLUDE_TABLES}
    excluded_columns = {name.lower() for name in settings.SCHEMA_EXCLUDE_COLUMNS}

    objects = [(n, "table") for n in inspector.get_table_names()]
    if settings.SCHEMA_INCLUDE_VIEWS:
        objects += [(n, "view") for n in inspector.get_view_names()]

    return {
        name: _describe(inspector, name, kind, excluded_columns)
        for name, kind in objects
        if name.lower() not in excluded_tables
    }


def format_schema_for_prompt(schema: dict) -> str:
    lines = ["Database dialect: MySQL", ""]

    for name, details in schema.items():
        label = "View" if details.get("type") == "view" else "Table"
        lines.append(f"{label}: {name}")

        for column in details["columns"]:
            nullable = "NULL" if column["nullable"] else "NOT NULL"
            comment = f" -- {column['comment']}" if column.get("comment") else ""
            lines.append(f"  - {column['name']} ({column['type']}, {nullable}){comment}")

        if details["primary_key"]:
            lines.append(f"  Primary Key: {', '.join(details['primary_key'])}")

        for fk in details["foreign_keys"]:
            local_columns = ", ".join(fk["columns"])
            referenced_columns = ", ".join(fk["referenced_columns"])
            lines.append(
                f"  Foreign Key: {local_columns} -> "
                f"{fk['referenced_table']}({referenced_columns})"
            )

        lines.append("")

    return "\n".join(lines)


@lru_cache(maxsize=1)
def get_cached_schema() -> dict:
    return get_database_schema()


@lru_cache(maxsize=1)
def get_schema_prompt() -> str:
    return format_schema_for_prompt(get_cached_schema())


def refresh_schema_cache() -> None:
    get_cached_schema.cache_clear()
    get_schema_prompt.cache_clear()
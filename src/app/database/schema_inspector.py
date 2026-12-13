from functools import lru_cache

from sqlalchemy import inspect

from app.config.settings import get_settings
from app.database.connection import get_dialect, get_engine

DIALECT_LABELS = {
    "mysql": "MySQL",
    "postgresql": "PostgreSQL",
}


def get_dialect_label() -> str:
    """Human-readable dialect name to put in the SQL-generation prompt."""
    return DIALECT_LABELS[get_dialect()]


def _describe(inspector, name: str, schema_name: str | None, kind: str) -> dict:
    columns = inspector.get_columns(name, schema=schema_name)

    primary_key: list = []
    foreign_keys: list = []
    if kind == "table":
        primary_key = inspector.get_pk_constraint(name, schema=schema_name).get(
            "constrained_columns", []
        )
        foreign_keys = inspector.get_foreign_keys(name, schema=schema_name)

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
    """
    Inspect the connected MySQL / PostgreSQL database.

    Returns tables (and views) with columns, comments, primary keys and
    foreign keys. Does not retrieve actual table records.
    Honors DB_SCHEMA (PostgreSQL) and SCHEMA_EXCLUDE_TABLES.
    """
    settings = get_settings()
    inspector = inspect(get_engine())
    schema_name = settings.DB_SCHEMA or None
    excluded = {name.lower() for name in settings.SCHEMA_EXCLUDE_TABLES}

    objects = [(n, "table") for n in inspector.get_table_names(schema=schema_name)]
    if settings.SCHEMA_INCLUDE_VIEWS:
        objects += [(n, "view") for n in inspector.get_view_names(schema=schema_name)]

    return {
        name: _describe(inspector, name, schema_name, kind)
        for name, kind in objects
        if name.lower() not in excluded
    }


def format_schema_for_prompt(schema: dict) -> str:
    """Convert the discovered schema into readable text for the SQL-generation LLM."""
    lines = [f"Database dialect: {get_dialect_label()}", ""]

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
    """Cached structured schema (used by the validator on every query)."""
    return get_database_schema()


@lru_cache(maxsize=1)
def get_schema_prompt() -> str:
    """Cached formatted schema for the LLM prompt."""
    return format_schema_for_prompt(get_cached_schema())


def refresh_schema_cache() -> None:
    """Call after the database structure changes."""
    get_cached_schema.cache_clear()
    get_schema_prompt.cache_clear()
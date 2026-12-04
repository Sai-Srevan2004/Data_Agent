from app.database.schema_inspector import (
    get_database_schema,
    format_schema_for_prompt,
)


def main():
    schema = get_database_schema()

    print("\nDISCOVERED DATABASE SCHEMA")
    print("=" * 60)

    for table_name, details in schema.items():
        print(f"\nTable: {table_name}")
        print("Columns:")

        for column in details["columns"]:
            print(
                f"  {column['name']} | "
                f"{column['type']} | "
                f"Nullable: {column['nullable']}"
            )

        print("Primary Key:", details["primary_key"])
        print("Foreign Keys:", details["foreign_keys"])

    print("\n\nSCHEMA FORMATTED FOR LLM")
    print("=" * 60)
    print(format_schema_for_prompt(schema))


if __name__ == "__main__":
    main()
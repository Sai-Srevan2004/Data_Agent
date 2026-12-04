from app.utils.sql_validator import validate_sql


test_queries = [
    (
        "SELECT * FROM customers",
        True,
    ),
    (
        "DELETE FROM customers",
        False,
    ),
    (
        "UPDATE customers SET name = 'Test'",
        False,
    ),
    (
        "DROP TABLE customers",
        False,
    ),
    (
        "SELECT * FROM unknown_table",
        False,
    ),
    (
        "SELECT * FROM customers; DELETE FROM customers",
        False,
    ),
]

for query, expected in test_queries:
    is_valid, message = validate_sql(query)

    print(f"\nQuery: {query}")
    print(f"Safe: {is_valid}")
    print(f"Message: {message}")
    print(f"Test: {'PASS' if is_valid == expected else 'FAIL'}")
from functools import lru_cache

from sqlalchemy import create_engine, event, text
from sqlalchemy.engine import URL, Engine

from app.config.settings import get_settings


@lru_cache(maxsize=1)
def get_engine() -> Engine:
    settings = get_settings()
    timeout_s = settings.DB_QUERY_TIMEOUT_SECONDS

    database_url = URL.create(
        drivername="mysql+pymysql",
        username=settings.DB_USER,
        password=settings.DB_PASSWORD.get_secret_value(),
        host=settings.DB_HOST,
        port=settings.DB_PORT,
        database=settings.DB_NAME,
    )

    engine = create_engine(
        database_url,
        pool_pre_ping=True,
        pool_size=5,
        max_overflow=5,
        pool_recycle=1800,
        pool_timeout=10,
        echo=False,
        connect_args={
            "connect_timeout": 5,
            "read_timeout": timeout_s * 2,
            "charset": "utf8mb4",
        },
    )

    # Defence in depth: the DB itself refuses writes and long queries
    # even if the validator is bypassed. The real fix is also a MySQL
    # user that only has GRANT SELECT.
    @event.listens_for(engine, "connect")
    def _session_guards(dbapi_conn, _record):
        cur = dbapi_conn.cursor()
        try:
            cur.execute("SET SESSION TRANSACTION READ ONLY")
            try:
                cur.execute(f"SET SESSION MAX_EXECUTION_TIME={timeout_s * 1000}")
            except Exception:  # MariaDB uses a different variable
                try:
                    cur.execute(f"SET SESSION max_statement_time={timeout_s}")
                except Exception:
                    pass
        finally:
            cur.close()

    return engine


def check_database_connection() -> bool:
    try:
        with get_engine().connect() as connection:
            connection.execute(text("SELECT 1"))
        return True
    except Exception:
        return False


def dispose_engine() -> None:
    if get_engine.cache_info().currsize:
        get_engine().dispose()
    get_engine.cache_clear()
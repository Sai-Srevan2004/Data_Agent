import re
from functools import lru_cache

from sqlalchemy import create_engine, event, text
from sqlalchemy.engine import URL, Engine

from app.config.settings import get_settings

# Install: pymysql, psycopg2-binary
DRIVERS = {
    "mysql": "mysql+pymysql",
    "postgresql": "postgresql+psycopg2",
}

_SAFE_IDENTIFIER = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def get_dialect() -> str:
    dialect = str(get_settings().DB_DIALECT).lower()
    if dialect not in DRIVERS:
        raise ValueError(
            f"Unsupported DB_DIALECT '{dialect}'. Supported: {', '.join(DRIVERS)}"
        )
    return dialect


def _build_url(dialect: str) -> URL:
    settings = get_settings()
    return URL.create(
        drivername=DRIVERS[dialect],
        username=settings.DB_USER,
        password=settings.DB_PASSWORD.get_secret_value(),
        host=settings.DB_HOST,
        port=settings.DB_PORT,
        database=settings.DB_NAME,
    )


def _connect_args(dialect: str, timeout_s: int) -> dict:
    settings = get_settings()

    if dialect == "mysql":
        return {
            "connect_timeout": 5,
            "read_timeout": timeout_s * 2,
            "charset": "utf8mb4",
        }

    # postgresql: set at connection start so it survives pool rollbacks.
    pg_options = (
        "-c default_transaction_read_only=on "
        f"-c statement_timeout={timeout_s * 1000}"
    )
    if settings.DB_SCHEMA:
        if not _SAFE_IDENTIFIER.match(settings.DB_SCHEMA):
            raise ValueError(f"Invalid DB_SCHEMA: {settings.DB_SCHEMA!r}")
        pg_options += f" -c search_path={settings.DB_SCHEMA}"

    return {"connect_timeout": 5, "options": pg_options}


def _register_mysql_guards(engine: Engine, timeout_s: int) -> None:
    """Defence in depth: MySQL refuses writes and long queries even if the validator is bypassed."""

    @event.listens_for(engine, "connect")
    def _guards(dbapi_conn, _record):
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


@lru_cache(maxsize=1)
def get_engine() -> Engine:
    settings = get_settings()
    dialect = get_dialect()
    timeout_s = int(settings.DB_QUERY_TIMEOUT_SECONDS)

    engine = create_engine(
        _build_url(dialect),
        pool_pre_ping=True,
        pool_size=5,
        max_overflow=5,
        pool_recycle=1800,
        pool_timeout=10,
        echo=False,
        connect_args=_connect_args(dialect, timeout_s),
    )

    if dialect == "mysql":
        _register_mysql_guards(engine, timeout_s)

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
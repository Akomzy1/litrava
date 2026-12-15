from alembic.config import Config
from alembic.script import ScriptDirectory
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.pool import NullPool, QueuePool

from app.config import API_DIR, Settings


def migrations() -> Config:
    config = Config(str(API_DIR / "alembic.ini"))
    config.set_main_option("script_location", str(API_DIR / "migrations"))
    return config


def current_head() -> str:
    return ScriptDirectory.from_config(migrations()).get_current_head()


def database(config: Settings, *, owner: bool = False) -> Engine:
    return create_engine(
        config.url(owner=owner),
        # Reuse local connections without caching a readiness or coverage result.
        poolclass=NullPool if owner else QueuePool,
        pool_pre_ping=not owner,
        hide_parameters=True,
        connect_args={
            "connect_timeout": 60 if owner else (15 if config.database == "litrava_test" else 2),
            "options": f"-c statement_timeout={60000 if owner else 3000} -c timezone=UTC",
        },
    )


def ready(engine: Engine, head: str) -> bool:
    with engine.connect() as conn:
        row = conn.execute(text(
            "SELECT version_num, postgis_version(), current_user "
            "FROM public.alembic_version"
        )).one()
        return row.version_num == head and bool(row[1]) and row[2] == "litrava_api"

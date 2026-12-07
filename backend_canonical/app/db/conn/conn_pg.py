from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy import create_engine

from app.config import get_settings_singleton
settings = get_settings_singleton()

PG_SYNC = (settings.PG_SYNC or "").strip()
if not PG_SYNC: raise RuntimeError("DB URL is not set.")

PG_ASYNC = (settings.PG_ASYNC or "").strip()
if not PG_ASYNC: raise RuntimeError("DB URL is not set.")

pg_engine_async = create_async_engine(
    PG_ASYNC,
    pool_pre_ping=True,
    pool_size=1,
    max_overflow=2,
    pool_recycle=1800,  # recycle before Aiven idle-times out connections
    echo=False,
)

pg_engine_sync = create_engine(PG_SYNC, pool_pre_ping=True)


async def get_pg_async_conn():
    async with pg_engine_async.connect() as conn, conn.begin(): # creates a connection and transaction
        yield conn  # ④ 把连接交给 endpoint

def get_pg_sync_conn():
    with pg_engine_sync.connect() as conn:
        yield conn


pg_session_factory = async_sessionmaker(
    pg_engine_async,
    expire_on_commit=False,  # required for async: avoids lazy reloads after commit
)


async def get_pg_async_session():
    # one session + one transaction per request:
    # commits on success, rolls back on exception
    async with pg_session_factory() as session, session.begin():
        yield session
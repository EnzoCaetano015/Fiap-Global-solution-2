import sqlite3

from sqlalchemy import create_engine, event
from sqlalchemy.engine import Engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from .config import DATABASE_URL
from .text import fold


@event.listens_for(Engine, 'connect')
def configure_sqlite(connection, _record):
    if isinstance(connection, sqlite3.Connection):
        connection.create_function('catalog_fold', 1, fold, deterministic=True)
        connection.execute('PRAGMA foreign_keys=ON')


engine = create_engine(
    DATABASE_URL,
    connect_args={'check_same_thread': False} if DATABASE_URL.startswith('sqlite') else {},
)
SessionLocal = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    pass


def get_session():
    with SessionLocal() as session:
        yield session


def init_db():
    from ..modules.catalog import models  # noqa: F401: register tables before creating them
    Base.metadata.create_all(engine)


if __name__ == '__main__':
    init_db()
    print('Estrutura do banco criada. Nenhum dado importado.')

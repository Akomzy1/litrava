from alembic import context
from sqlalchemy import text

from app.config import settings
from app.db import database

config = context.config
test = config.attributes.get("test", False)
engine = database(settings(test=test), owner=True)
with engine.connect() as connection:
    if test:
        identity = connection.execute(text(
            "SELECT current_database(), shobj_description(oid, 'pg_database') "
            "FROM pg_database WHERE datname = current_database()"
        )).one()
        if tuple(identity) != ("litrava_test", "Litrava M0 isolated test database"):
            raise RuntimeError("Refusing migration outside the isolated test database")
        connection.commit()
    context.configure(connection=connection, transactional_ddl=True)
    with context.begin_transaction():
        context.run_migrations()

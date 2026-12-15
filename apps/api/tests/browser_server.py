"""One-off M2 browser rehearsal. Run only after pytest, with the demo API stopped."""

from contextlib import contextmanager
from threading import Lock
from unittest.mock import patch

import uvicorn
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.config import settings
from app.db import database
from app.main import create_app


def serve():
    config = settings(test=True)
    db = database(config)
    mutex = Lock()
    with db.connect() as conn:
        marker = conn.execute(
            text("""SELECT current_database(),shobj_description(oid,'pg_database')
               FROM pg_database WHERE datname=current_database()""")
        ).one()
        if tuple(marker) != ("litrava_test", "Litrava M0 isolated test database"):
            raise RuntimeError("Use the isolated test database only")

        # End the read-only marker check. Start the rehearsal clock on the first request.
        conn.commit()

        @contextmanager
        def scoped():
            with mutex:
                if not conn.in_transaction():
                    conn.begin()
                    conn.execute(text("SET LOCAL statement_timeout='12s'"))
                try:
                    with conn.begin_nested():
                        yield conn
                except SQLAlchemyError as error:
                    print("Rehearsal DB error",type(error).__name__,type(getattr(error,"orig",None)).__name__,flush=True)
                    raise

        # Preserve normal route checks. Isolate the entire rehearsal in one outer transaction.
        with patch.object(db, "begin", scoped), patch("app.main.database", return_value=db):
            app = create_app(config)

            @app.middleware("http")
            async def identify(request, call_next):
                response = await call_next(request)
                response.headers["X-Local-Rehearsal"] = "rollback"
                return response

            try:
                uvicorn.run(app, host="127.0.0.1", port=8000, access_log=False)
            finally:
                conn.rollback()


if __name__ == "__main__":
    serve()

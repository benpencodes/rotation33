"""Flask app factory, request session lifecycle, and routes.

Phase 0 stands up the factory and the session lifecycle only; the screens
arrive in Phase 6. Keeping the shape here from the start means later phases add
routes rather than discover the wiring.
"""

from __future__ import annotations

from flask import Flask, g, render_template

import infra


def create_app() -> Flask:
    infra.init_engine()

    app = Flask(__name__)

    @app.teardown_appcontext
    def close_session(exception: BaseException | None) -> None:
        """Roll back a still-dirty session, then close.

        Views commit explicitly on the success path. Committing here instead
        would commit the finished half of a request that raised partway
        through, since teardown runs on the exception path too (RFC section 10).
        """
        session = g.pop("db", None)
        if session is None:
            return
        if exception is not None or session.dirty or session.new or session.deleted:
            session.rollback()
        session.close()

    @app.route("/")
    def home() -> str:
        return render_template("index.html")

    return app


def db():
    """The request-scoped session, opened on first use."""
    if "db" not in g:
        g.db = infra.session()
    return g.db

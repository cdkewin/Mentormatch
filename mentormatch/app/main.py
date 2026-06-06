"""MentorMatch API application factory and router wiring."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine

# Origins allowed to call the API from a browser (the React dev server).
ALLOWED_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]


def create_app() -> FastAPI:
    app = FastAPI(
        title="MentorMatch API",
        description=(
            "MVP for MentorMatch — matching student entrepreneurs with "
            "volunteer mentors. See /docs to try it out."
        ),
        version="0.1.0",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=ALLOWED_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Routers are registered here as they are implemented.
    from app.routers import auth, dashboard, profiles, requests

    app.include_router(auth.router)
    app.include_router(profiles.router)
    app.include_router(requests.router)
    app.include_router(dashboard.router)

    @app.get("/", tags=["meta"])
    def root():
        return {"name": "MentorMatch API", "docs": "/docs"}

    return app


def init_db() -> None:
    """Create tables. Imported for side effects in models registration."""
    import app.models  # noqa: F401

    Base.metadata.create_all(bind=engine)


# Create tables on import for the dev server (uvicorn app.main:app).
init_db()
app = create_app()

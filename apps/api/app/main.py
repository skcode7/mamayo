from __future__ import annotations

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.orm import Session

from .config import Settings, get_settings
from .activity_notes.router import router as activity_notes_router
from .ai.router import router as ai_router
from .analysis.router import router as analysis_router
from .auth.deps import require_auth
from .auth.router import router as auth_router
from .changelog.router import router as changelog_router
from .competitions.router import router as competitions_router
from .coros.router import router as coros_router
from .exercise_feedback.router import router as exercise_feedback_router
from .crypto import TokenCipher
from .dashboard.router import router as dashboard_router
from .db import make_engine, make_session_factory
from .deps import get_db
from .goals.router import router as goals_router
from .health.router import router as health_router
from .manual_sync.router import router as manual_sync_router
from .plans.router import router as plans_router
from .profile.router import router as profile_router
from .session_detail.router import router as session_detail_router
from .sports.router import router as sports_router
from .workout_suggestion.router import router as workout_suggestion_router


def create_app(settings: Settings | None = None) -> FastAPI:
    current = settings or get_settings()
    engine = make_engine(current.database_url)
    session_factory = make_session_factory(engine)

    app = FastAPI(title="Mamayo API", version="1.0.0")
    app.state.settings = current
    app.state.engine = engine
    app.state.session_factory = session_factory
    app.state.cipher = TokenCipher(current.token_encryption_key)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=current.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    protected = [Depends(require_auth)]
    app.include_router(auth_router)
    app.include_router(coros_router, dependencies=protected)
    app.include_router(sports_router, dependencies=protected)
    app.include_router(health_router, dependencies=protected)
    app.include_router(manual_sync_router, dependencies=protected)
    app.include_router(plans_router, dependencies=protected)
    app.include_router(profile_router, dependencies=protected)
    app.include_router(competitions_router, dependencies=protected)
    app.include_router(changelog_router, dependencies=protected)
    app.include_router(dashboard_router, dependencies=protected)
    app.include_router(goals_router, dependencies=protected)
    app.include_router(ai_router, dependencies=protected)
    app.include_router(activity_notes_router, dependencies=protected)
    app.include_router(analysis_router, dependencies=protected)
    app.include_router(exercise_feedback_router, dependencies=protected)
    app.include_router(session_detail_router, dependencies=protected)
    app.include_router(workout_suggestion_router, dependencies=protected)

    @app.get("/health", tags=["health"])
    def health(db: Session = Depends(get_db)) -> dict:
        db.execute(text("SELECT 1"))
        return {"status": "ok"}

    return app


app = create_app()

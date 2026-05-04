import logging

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.routes.admin import router as admin_router
from app.routes.analysis import router as analysis_router
from app.routes.auth import router as auth_router
from app.routes.billing import router as billing_router
from app.routes.dashboard import router as dashboard_router
from app.routes.health import router as health_router
from app.routes.internal import router as internal_router
from app.routes.matches import router as matches_router
from app.routes.players import router as players_router
from app.routes.teams import router as teams_router

logging.basicConfig(level=settings.LOG_LEVEL)
logger = logging.getLogger(__name__)

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    docs_url="/docs" if settings.docs_enabled else None,
    redoc_url="/redoc" if settings.docs_enabled else None,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.exception("Unhandled error on %s %s", request.method, request.url.path)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"},
    )

API_PREFIX = "/api/v1"

app.include_router(health_router, prefix=API_PREFIX, tags=["health"])
app.include_router(auth_router, prefix=API_PREFIX)
app.include_router(admin_router, prefix=API_PREFIX)
app.include_router(billing_router, prefix=API_PREFIX)
app.include_router(dashboard_router, prefix=API_PREFIX)
app.include_router(teams_router, prefix=API_PREFIX)
app.include_router(players_router, prefix=API_PREFIX)
app.include_router(matches_router, prefix=API_PREFIX)
app.include_router(internal_router, prefix=API_PREFIX)
app.include_router(analysis_router, prefix=API_PREFIX)


@app.get("/")
async def root():
    return {"project": settings.PROJECT_NAME, "version": settings.VERSION}

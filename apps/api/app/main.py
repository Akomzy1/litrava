import asyncio
from typing import Literal
from uuid import uuid4

from fastapi import FastAPI, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict
from sqlalchemy.exc import SQLAlchemyError

from app.config import Settings, settings
from app.coverage import router
from app.db import current_head, database, ready
from app.workspace import router as workspace


class Health(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    status: Literal["ok"]
    mode: Literal["simulation"]


class Readiness(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    status: Literal["ready", "unavailable"]
    mode: Literal["simulation"]


def create_app(config: Settings) -> FastAPI:
    service = FastAPI(
        title="LitravaEnergies Simulation", version="1.0.0",
        openapi_url="/api/v1/openapi.json", docs_url=None, redoc_url=None,
    )
    service.state.journal_key = config.session_secret
    engine = database(config)
    head = current_head()
    service.include_router(router(engine))
    service.include_router(workspace(engine, config.session_secret))

    @service.exception_handler(SQLAlchemyError)
    async def unavailable(request, error):
        return JSONResponse({"detail": "Storage unavailable. Try again."},status_code=503)

    @service.exception_handler(RequestValidationError)
    async def invalid(request, error):
        return JSONResponse({"detail": "Check your entries and try again."},status_code=422)

    @service.middleware("http")
    async def headers(request: Request, call_next):
        request.state.request_id = uuid4()
        response = await call_next(request)
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Request-ID"] = str(request.state.request_id)
        return response

    @service.get("/api/v1/health")
    async def health() -> Health:
        return Health(status="ok", mode="simulation")

    @service.get("/api/v1/ready", responses={503: {"model": Readiness}})
    async def readiness(response: Response) -> Readiness:
        try:
            available = await asyncio.wait_for(asyncio.to_thread(ready, engine, head), 4)
        except (TimeoutError, SQLAlchemyError):
            available = False
        if not available:
            response.status_code = 503
        return Readiness(status="ready" if available else "unavailable", mode="simulation")

    return service


app = create_app(settings())

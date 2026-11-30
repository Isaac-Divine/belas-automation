import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api.routes import appointments, customers, leads
from app.core.config import get_settings
from app.core.exceptions import NotFoundError

settings = get_settings()

logging.basicConfig(level=logging.DEBUG if settings.debug else logging.INFO)
logger = logging.getLogger(__name__)

# Note: FastAPI's own `debug=` flag is deliberately NOT used. It makes the server
# return full stack traces to API users, which this project must never do.
app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="Backend for business workflow automation: customers, leads and appointments.",
)


@app.exception_handler(NotFoundError)
async def handle_not_found(request: Request, exc: NotFoundError) -> JSONResponse:
    return JSONResponse(status_code=404, content={"detail": str(exc)})


@app.exception_handler(Exception)
async def handle_unexpected_error(request: Request, exc: Exception) -> JSONResponse:
    # Full details go to the server log only; the client gets a generic message.
    logger.error(
        "Unhandled error on %s %s", request.method, request.url.path, exc_info=exc
    )
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})


@app.get("/health", tags=["health"])
def health() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(customers.router, prefix="/api/v1")
app.include_router(leads.router, prefix="/api/v1")
app.include_router(appointments.router, prefix="/api/v1")

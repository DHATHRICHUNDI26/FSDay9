"""FastAPI entry point for the Activity 2 application."""

from __future__ import annotations

import logging

from fastapi import FastAPI, HTTPException, status

from config import settings
from utils import build_message_response, configure_logging

configure_logging(settings.log_level)
logger = logging.getLogger(__name__)

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    debug=settings.debug,
)


@app.get("/", status_code=status.HTTP_200_OK)
def hello() -> dict[str, str]:
    """Return the existing welcome message."""
    try:
        return build_message_response(settings.greeting)
    except Exception as exc:
        logger.exception("Unable to build the hello response.")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        ) from exc

@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "healthy"}
if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
    )

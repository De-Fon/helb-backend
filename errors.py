from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from datetime import datetime, timezone
import logging

# ─────────────────────────────────────────
# Configure logging
# ─────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger("helb_api")

# Every error our API returns will look like this:
# {
#     "error": true,
#     "status_code": 404,
#     "message": "Human readable explanation",
#     "details": "More specific info if available",
#     "timestamp": "2026-04-30T10:00:00Z"
# }


def error_response(status_code: int, message: str, details: str = None) -> dict:
    """
    Builds a consistent error response dictionary.
    Called whenever we need to return an error.
    """
    response = {
        "error": True,
        "status_code": status_code,
        "message": message,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }
    if details:
        response["details"] = details
    return response


# ─────────────────────────────────────────
# Handler 1: HTTPException
# Catches all raise HTTPException(...) calls
# ─────────────────────────────────────────
async def http_exception_handler(request: Request, exc: HTTPException):
    """
    Overrides FastAPI's default HTTPException format.
    Default returns: {"detail": "..."}
    Ours returns: {"error": true, "status_code": ..., "message": ...}
    """
    logger.warning(
        f"HTTP {exc.status_code} | {request.method} {request.url} | {exc.detail}"
    )
    return JSONResponse(
        status_code=exc.status_code,
        content=error_response(
            status_code=exc.status_code,
            message=exc.detail
        )
    )


# ─────────────────────────────────────────
# Handler 2: Validation errors (Pydantic)
# Catches 422 errors from bad request bodies
# ─────────────────────────────────────────
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """
    Overrides FastAPI's default 422 validation error format.
    Extracts the field-level errors into a readable format.
    """
    # Extract each individual field error
    field_errors = []
    for error in exc.errors():
        field_errors.append({
            "field": " → ".join(str(loc) for loc in error["loc"]),
            "message": error["msg"],
            "invalid_value": error.get("input")
        })

    logger.warning(
        f"Validation error | {request.method} {request.url} | {field_errors}"
    )

    return JSONResponse(
        status_code=422,
        content=error_response(
            status_code=422,
            message="Request validation failed. Check your input data.",
            details=field_errors
        )
    )


# ─────────────────────────────────────────
# Handler 3: Unhandled exceptions
# Catches anything we didn't anticipate
# ─────────────────────────────────────────
async def general_exception_handler(request: Request, exc: Exception):
    """
    Catches any exception that wasn't handled elsewhere.
    Logs the full error internally.
    Returns a safe, generic message to the client.
    """
    # Log the FULL error internally (with stack trace)
    logger.error(
        f"Unhandled exception | {request.method} {request.url}",
        exc_info=True    # Includes full traceback in logs
    )

    # Return a SAFE message to client — no internal details leaked
    return JSONResponse(
        status_code=500,
        content=error_response(
            status_code=500,
            message="An unexpected error occurred. Please try again later."
            # Notice: no mention of what actually went wrong
            # The real error is in your logs, not the response
        )
    )
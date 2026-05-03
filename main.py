from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware

from errors import (
    http_exception_handler,
    validation_exception_handler,
    general_exception_handler,
    logger
)
from routers.auth_router import router as auth_router
from routers.applications_router import router as applications_router

app = FastAPI(
    title="HELB Management API",
    description="Backend for managing HELB loan applications",
    version="1.0.0"
)

# ── Exception handlers ────────────────────
app.add_exception_handler(HTTPException, http_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(Exception, general_exception_handler)

# ── Middleware ────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ───────────────────────────────
app.include_router(auth_router)
app.include_router(applications_router)
# include_router registers all routes from that router into the app
# prefix + individual paths combine:
# auth_router prefix="/auth" + "/register" = POST /auth/register
# applications_router prefix="/applications" + "/{id}" = GET /applications/{id}


@app.get("/", tags=["Health"])
async def root():
    return {"message": "HELB Management API", "docs": "/docs"}


@app.get("/health", tags=["Health"])
async def health_check():
    return {"status": "healthy", "version": "1.0.0"}
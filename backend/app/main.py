import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .routes import router as invoices_router

_DEFAULT_ORIGINS = "http://localhost,http://localhost:5173"


def create_app() -> FastAPI:
    app = FastAPI(title="Invoice Ledger API", version="1.0.0")

    allowed_origins = os.environ.get("ALLOWED_ORIGINS", _DEFAULT_ORIGINS).split(",")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=[o.strip() for o in allowed_origins],
        allow_credentials=False,
        allow_methods=["GET"],
        allow_headers=["*"],
    )

    app.include_router(invoices_router)

    @app.get("/health", tags=["system"])
    def health_check() -> dict[str, str]:
        return {"status": "healthy"}

    return app


app = create_app()

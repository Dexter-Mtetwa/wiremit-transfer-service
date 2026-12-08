from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.database import get_db_connection
from app.routes.transfers import router as transfers_router

app = FastAPI(
    title="Wiremit Transfer Service",
    description="A simple international transfer service API",
    version="1.0.0",
)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
):
    errors = [
        error["msg"]
        for error in exc.errors()
    ]

    return JSONResponse(
        status_code=400,
        content={"detail": errors},
    )

app.include_router(transfers_router)


@app.get("/health")
def health_check():
    try:
        with get_db_connection() as conn:
            conn.execute("SELECT 1")

        return {"status": "ok"}

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Database unavailable",
        )
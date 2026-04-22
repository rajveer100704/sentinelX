from fastapi import FastAPI
from sentinelx.api.routes import router
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
import logging

app = FastAPI(title="SentinelX Core: AI Control Plane")

@app.on_event("startup")
def startup_event():
    logging.info("SentinelX Core initialized successfully.")

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):
    return JSONResponse(
        status_code=400,
        content={
            "response": "Invalid request",
            "blocked": True,
            "risk_score": 1.0,
            "risk_level": "high",
            "trace": {
                "decision_path": ["validation: failed"],
                "confidence": 1.0
            }
        }
    )

app.include_router(router)

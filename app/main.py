"""FastAPI application entry point."""

from fastapi import APIRouter, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse

from app.__version__ import get_version
from app.common.config import API_PORT, FASTAPI_CONFIG
from app.routes.aws_services_routes import router
from app.routes.dynamodb_routes import router as dynamodb_router
from app.routes.sqs_routes import router as sqs_router

app = FastAPI(**FASTAPI_CONFIG)

# Libera geral pra facilitar o desenvolvimento do front local
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", include_in_schema=False)
def root():
    """Redirects the root URL to the API documentation.

    This endpoint is not included in the OpenAPI schema, serving only as
    a convenience for users to quickly access the documentation.
    """

    return RedirectResponse(url="/docs")


@app.get("/health", tags=["health"])
def health():
    """Simple health check endpoint.

    Returns:
        dict: The current service status and application version.
    """

    return {"status": "ok", "version": get_version()}


api_router = APIRouter()
api_router.include_router(router, tags=["aws_s3"])
api_router.include_router(dynamodb_router, tags=["aws_dynamodb"])
api_router.include_router(sqs_router, tags=["aws_sqs"])
app.include_router(api_router)

if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="0.0.0.0", port=API_PORT, reload=True)

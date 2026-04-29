import logging
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.api import api_router


def _build_cors_origins() -> list[str]:
	raw = os.getenv("CORS_ORIGINS", "*").strip()
	if raw == "*":
		return ["*"]
	return [origin.strip() for origin in raw.split(",") if origin.strip()]


def create_app() -> FastAPI:
	logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO"))

	app = FastAPI(
		title="NexusAI",
		version=os.getenv("APP_VERSION", "0.1.0"),
		description="NexusAI multi-agent ATS backend",
		docs_url="/docs",
		redoc_url="/redoc",
		openapi_url="/openapi.json",
	)

	app.add_middleware(
		CORSMiddleware,
		allow_origins=_build_cors_origins(),
		allow_credentials=True,
		allow_methods=["*"],
		allow_headers=["*"],
	)

	app.include_router(api_router, prefix="/api/v1")

	@app.get("/healthz", tags=["system"])
	def health_check() -> dict[str, str]:
		return {"status": "ok"}

	@app.get("/readyz", tags=["system"])
	def readiness_check() -> dict[str, str]:
		return {"status": "ready"}

	return app


app = create_app()


if __name__ == "__main__":
	import uvicorn

	uvicorn.run(
		"app.main:app",
		host=os.getenv("HOST", "0.0.0.0"),
		port=int(os.getenv("PORT", "8000")),
		reload=os.getenv("RELOAD", "false").lower() == "true",
	)

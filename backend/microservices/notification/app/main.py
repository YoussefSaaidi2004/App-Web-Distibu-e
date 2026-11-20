"""Notification microservice - entry point.

Run:  uvicorn app.main:app --reload --port 8084
  or: python -m app.main
"""
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.routers import notification

# The port comes from the environment so that several instances can be started:
#   PORT=8084 python -m app.main     and     PORT=8094 python -m app.main
PORT = int(os.getenv("PORT", "8084"))
EUREKA_SERVER = os.getenv("EUREKA_SERVER", "http://localhost:8761/eureka")
# Set EUREKA_ENABLED=false to run the service without Eureka (e.g. unit tests)
EUREKA_ENABLED = os.getenv("EUREKA_ENABLED", "true").lower() == "true"
# Import py-eureka-client only when Eureka registration is enabled. This keeps
# endpoint unit tests independent from the discovery server dependency.
eureka_client = None
if EUREKA_ENABLED:
    import py_eureka_client.eureka_client as eureka_client

INSTANCE_HOST = os.getenv("HOST_NAME", "localhost")


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Register NOTIFICATION in Eureka at startup, unregister at shutdown."""
    if EUREKA_ENABLED:
        await eureka_client.init_async(
            eureka_server=EUREKA_SERVER,
            app_name="NOTIFICATION",
            instance_host=INSTANCE_HOST,
            instance_ip=os.getenv("IP_ADDR", "127.0.0.1"),
            instance_port=PORT,
            # unique per instance -> several instances can run side by side
            instance_id=f"{INSTANCE_HOST}:notification:{PORT}",
            renewal_interval_in_secs=30,   # heartbeat
            duration_in_secs=90,           # lease expiration
            home_page_url=f"http://{INSTANCE_HOST}:{PORT}/",
            status_page_url=f"http://{INSTANCE_HOST}:{PORT}/info",
            health_check_url=f"http://{INSTANCE_HOST}:{PORT}/health",
        )
    yield
    if EUREKA_ENABLED:
        await eureka_client.stop_async()

app = FastAPI(
    title="Notification Microservice API",
    version="1.0.0",
    description=(
        "Notification microservice (Python / FastAPI, no database). "
        "Health and service metadata endpoints are provided; notification business logic remains to be developed by students."
    ),
    contact={"name": "Badia Abouhdid"},
    servers=[{"url": f"http://localhost:{PORT}", "description": "Local"}],
    # Same URLs as the other microservices of the project
    docs_url="/swagger-ui",       # Swagger UI
    openapi_url="/v3/api-docs",   # OpenAPI JSON
    redoc_url="/redoc",           # alternative documentation
    lifespan=lifespan,
)


# Health and service metadata endpoints used by Eureka.
@app.get("/health", tags=["Health"])
async def health():
    return {"status": "UP"}


@app.get("/info", tags=["Info"])
async def info():
    return {"name": "notification", "version": app.version}


app.include_router(notification.router)

# TODO (students): if you add other routers, include them here.


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="0.0.0.0", port=PORT)

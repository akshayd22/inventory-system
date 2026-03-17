import logging
import time
import uuid
from fastapi import FastAPI, Request
from .routers import stock, vendors, orders
from .logging_config import setup_logging

setup_logging()
logger = logging.getLogger(__name__)

app = FastAPI(title="Multi-Vendor Inventory System")

# Register all route groups
app.include_router(stock.router)
app.include_router(vendors.router)
app.include_router(orders.router)


@app.middleware("http")
async def request_logging_middleware(request: Request, call_next):
    request_id = str(uuid.uuid4())
    start_time = time.perf_counter()

    response = await call_next(request)

    duration_ms = (time.perf_counter() - start_time) * 1000
    logger.info(
        "request_id=%s method=%s path=%s status=%s duration_ms=%.2f",
        request_id,
        request.method,
        request.url.path,
        response.status_code,
        duration_ms,
    )
    response.headers["X-Request-ID"] = request_id
    return response

@app.get("/")
def root():
    return {"message": "Inventory System is running"}

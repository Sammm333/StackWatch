from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from prometheus_fastapi_instrumentator import Instrumentator

import time
import logging
import random

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title = "StackWatch Demo App", version = "1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

Instrumentator().instrument(app).expose(app) 

@app.get("/health")
def health():
    return {"status": "ok", "service": "StackWatch-App"}

@app.get("/api/users")
def get_users():
    # Simulate delay like a real DB
    time.sleep(random.uniform(0.01, 0.2))
    return {"users": [{"id": i, "name": f"User {i}"} for i in range(1, 11)]}

@app.get("/api/users/{user_id}")
def get_user(user_id: int):
    time.sleep(random.uniform(0.05, 0.5))
    if user_id > 100:
        logger.error(f"User ID {user_id} not found")
        raise HTTPException(status_code=404, detail="User not found")
    return {"id": user_id, "name": f"User {user_id}", "email": f"user{user_id}@example.com"}

@app.get("/api/orders")
def get_orders():
    time.sleep(random.uniform(0.1, 0.3))
    # Simulate 10% failure rate - error metrics

    if random.random() < 0.1:
        logger.error("Order processing failed")
        raise HTTPException(status_code=500, detail="Failed to retrieve orders")
    order_id = random.randint(1000, 9999)
    logger.info(f"Order {order_id} retrieved successfully")
    return {"orders": order_id, "status": "created"}


@app.get("/api/stats")
def get_stats():
    time.sleep(random.uniform(0.3, 0.6))
    # Simulate a slow endpoint

    return {
        "total_users": random.randint(950, 1050),
        "total_orders": random.randint(4800, 5200),
        "revenue": round(random.uniform(48000, 52000), 2)
    }

@app.get("/api/error")
def slow_endpoint():
    #  Intentionally slow - will trigger latency alerts later

    time.sleep(random.uniform(1, 3.0))
    logger.warning("Slow endpoint called - response took over 1 second")
    return {"message": "This endpoint is intentionally slow"}
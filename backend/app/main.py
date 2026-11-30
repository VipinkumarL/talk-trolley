from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .db import init_db
from .routers import checkout, compare, converse, lists, search


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="TalkTrolley API", version="0.2.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Local hackathon prototype; restrict before deployment.
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(converse.router)
app.include_router(lists.router)
app.include_router(search.router)
app.include_router(compare.router)
app.include_router(checkout.router)


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "service": "talktrolley-api",
        "version": app.version,
        "mode": "demo",
        "data_source": "simulated",
        "catalogue_skus": 60,
        "features": ["rule_parser", "session_list", "basket_comparison", "checkout_handoff"],
        "llm_integration": "not_connected",
        "message": "Rule-based demo mode. Retailer prices, availability and ETA are simulated.",
    }

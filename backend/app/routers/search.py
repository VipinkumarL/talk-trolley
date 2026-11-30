from fastapi import APIRouter, Query
from ..db import load_catalogue

router = APIRouter(prefix="/api", tags=["search"])


@router.get("/search")
def search_catalogue(q: str = Query(min_length=1, max_length=80)):
    q = q.lower().strip()
    matches = []
    seen = set()
    for product in load_catalogue():
        text = " ".join([product["canonical_name"], product["display_name"], product["brand"], *product.get("aliases", [])]).lower()
        if q in text and product["canonical_name"] not in seen:
            seen.add(product["canonical_name"])
            matches.append({"name": product["canonical_name"], "display_name": product["display_name"], "category": product["category"], "brand": product["brand"]})
    return {"query": q, "results": matches[:15], "data_source": "simulated"}

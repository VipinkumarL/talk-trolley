from fastapi import APIRouter, HTTPException, Query
from ..db import load_catalogue, load_session, save_session
from ..services.comparator import compare_basket

router = APIRouter(prefix="/api", tags=["compare"])


@router.post("/compare/{session_id}")
def compare(session_id: str, preference: str | None = Query(default=None, pattern="^(cheapest|fastest)$")):
    session = load_session(session_id)
    if not session["items"]:
        raise HTTPException(status_code=400, detail="Add at least one item before comparing.")
    comparison = compare_basket(session["items"], load_catalogue(), preference)
    session["last_comparison"] = comparison
    session["state"] = "comparing"
    session["selected_retailer"] = None
    save_session(session)
    return comparison

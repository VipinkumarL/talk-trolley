from fastapi import APIRouter, HTTPException
from ..models import ConfirmRequest
from ..db import load_session, save_session

router = APIRouter(prefix="/api", tags=["checkout"])


@router.post("/checkout/confirm")
def confirm_handoff(request: ConfirmRequest):
    session = load_session(request.session_id)
    if not request.approved:
        session["state"] = "collecting"
        session["selected_retailer"] = None
        save_session(session)
        return {"status": "cancelled", "message": "Handoff cancelled. No order was placed."}
    retailer = request.retailer or session.get("selected_retailer")
    if session.get("state") not in {"awaiting_confirmation", "handoff_ready"} or not retailer:
        raise HTTPException(status_code=409, detail="Compare and select a retailer before confirming.")
    session["selected_retailer"] = retailer
    session["state"] = "handoff_ready"
    save_session(session)
    comparison = session.get("last_comparison") or {}
    quote = next((x for x in comparison.get("platforms", []) if x["platform"] == retailer), None)
    return {
        "status": "handoff_ready",
        "retailer": retailer,
        "quote": quote,
        "message": "Approval recorded for this demo. No retailer cart was created, no order was placed, and no payment was made.",
        "data_source": "simulated",
        "order_placed": False,
        "payment_taken": False,
    }

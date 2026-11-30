from fastapi import APIRouter
from ..models import ConversationRequest
from ..nlu.rule_parser import parse_transcript
from ..db import load_catalogue, load_session, save_session
from ..services.list_manager import apply_command
from ..services.comparator import compare_basket
from ..services.dialog import response_for

router = APIRouter(prefix="/api", tags=["conversation"])


@router.post("/converse")
def converse(request: ConversationRequest):
    parsed = parse_transcript(request.transcript, request.language)
    command = parsed.to_dict()
    session = load_session(request.session_id)

    if parsed.intent in {"add", "remove", "update"}:
        session = apply_command(request.session_id, parsed.intent, command["items"])
    elif parsed.intent == "choose":
        comparison = session.get("last_comparison")
        selected = parsed.retailer or (comparison or {}).get("recommended_platform")
        if selected:
            session["selected_retailer"] = selected
            session["state"] = "awaiting_confirmation"
            save_session(session)
    elif parsed.intent == "confirm":
        if session.get("state") == "awaiting_confirmation" and session.get("selected_retailer"):
            session["state"] = "handoff_ready"
            save_session(session)

    comparison = None
    if (parsed.compare_requested and parsed.intent not in {"choose", "confirm"}) or parsed.intent == "compare":
        if session["items"]:
            comparison = compare_basket(session["items"], load_catalogue(), parsed.preference)
            session["last_comparison"] = comparison
            session["state"] = "comparing"
            session["selected_retailer"] = None
            save_session(session)

    # Reflect current data after any state transitions.
    session = load_session(request.session_id)
    message = response_for(parsed.intent, len(session["items"]), comparison, session["state"])
    if parsed.intent == "choose" and not session.get("selected_retailer"):
        message = "I need a basket comparison before choosing a retailer. Say compare first."
    return {
        "session_id": request.session_id,
        "assistant_message": message,
        "intent": parsed.intent,
        "state": session["state"],
        "selected_retailer": session.get("selected_retailer"),
        "list": session["items"],
        "comparison": comparison or session.get("last_comparison"),
        "data_source": "simulated",
        "parsed": command,
    }

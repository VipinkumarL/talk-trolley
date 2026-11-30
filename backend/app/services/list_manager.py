"""Session-backed grocery list operations."""
from ..db import load_session, save_session


def get_list(session_id: str) -> dict:
    return load_session(session_id)


def _merge_item(items: list[dict], incoming: dict, replace: bool = False) -> list[dict]:
    name = incoming["name"]
    for item in items:
        if item["name"] == name:
            if replace:
                item.update(incoming)
            else:
                # Additive requests accumulate only when the same unit is used.
                if item.get("unit") == incoming.get("unit"):
                    item["quantity"] = round(float(item.get("quantity", 1)) + float(incoming.get("quantity", 1)), 3)
                else:
                    item.update(incoming)
            return items
    items.append(incoming)
    return items


def apply_command(session_id: str, intent: str, parsed_items: list[dict]) -> dict:
    session = load_session(session_id)
    if intent in {"add", "update"}:
        for item in parsed_items:
            _merge_item(session["items"], item, replace=(intent == "update"))
        session["state"] = "collecting"
    elif intent == "remove":
        names = {item["name"] for item in parsed_items}
        session["items"] = [item for item in session["items"] if item["name"] not in names]
        session["state"] = "collecting"
    session["last_comparison"] = None
    session["selected_retailer"] = None
    save_session(session)
    return session


def update_item(session_id: str, operation: str, item: dict) -> dict:
    session = load_session(session_id)
    if operation == "remove":
        session["items"] = [x for x in session["items"] if x["name"] != item["name"]]
    elif operation in {"add", "update"}:
        _merge_item(session["items"], item, replace=(operation == "update"))
    session["last_comparison"] = None
    session["selected_retailer"] = None
    session["state"] = "collecting"
    save_session(session)
    return session

def response_for(intent: str, item_count: int, comparison: dict | None = None, state: str = "collecting") -> str:
    if intent == "add":
        return f"Added your items. Your list now has {item_count} item types."
    if intent == "update":
        return "Updated your grocery list."
    if intent == "remove":
        return f"Removed the requested items. Your list now has {item_count} item types."
    if intent == "compare" and comparison:
        return f"I compared the full basket. The lowest-total simulated option is {comparison['recommended_retailer']}. {comparison['recommendation_reason']}"
    if intent == "choose":
        return "Please review the retailer and total, then say yes to approve the handoff."
    if intent == "confirm" and state == "handoff_ready":
        return "Approved. This is only a retailer handoff summary; no cart was created and no order was placed. You complete checkout and payment yourself."
    if intent == "confirm":
        return "There is nothing waiting for approval yet. Compare your basket and choose a retailer first."
    if intent == "unknown":
        return "I didn't catch a grocery action. Try adding an item, removing an item, or saying compare."
    return "Your grocery list is ready. You can add, remove, update, or compare the basket."

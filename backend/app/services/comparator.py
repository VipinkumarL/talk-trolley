"""Whole-basket comparison over explicitly simulated retailer catalogue data."""
from ..services.matcher import best_pack_plan


def build_platform_quote(platform: str, requested_items: list[dict], catalogue: list[dict]) -> dict:
    lines, missing = [], []
    for item in requested_items:
        plan = best_pack_plan(item, platform, catalogue)
        if plan is None:
            missing.append(item["name"])
        else:
            lines.append(plan)
    subtotal = round(sum(x["line_total"] for x in lines), 2)
    delivery_fee = 0 if subtotal >= 199 else 25
    handling_fee = 6
    small_cart_fee = 0 if subtotal >= 99 else 15
    total = round(subtotal + delivery_fee + handling_fee + small_cart_fee, 2)
    eta = "12–22 min" if platform == "zepto" else "18–28 min"
    return {
        "platform": platform,
        "retailer": "Zepto" if platform == "zepto" else "Swiggy Instamart",
        "source": "simulated",
        "currency": "INR",
        "items": lines,
        "missing_items": missing,
        "subtotal": subtotal,
        "delivery_fee": delivery_fee,
        "handling_fee": handling_fee,
        "small_cart_fee": small_cart_fee,
        "total": total,
        "eta": eta,
        "eta_min": 12 if platform == "zepto" else 18,
        "complete": len(missing) == 0,
    }


def compare_basket(requested_items: list[dict], catalogue: list[dict], preference: str | None = None) -> dict:
    from ..adapters.zepto_sim import ZeptoSimulator
    from ..adapters.instamart_sim import InstamartSimulator

    quotes = [ZeptoSimulator().quote(requested_items, catalogue), InstamartSimulator().quote(requested_items, catalogue)]
    if preference == "fastest":
        recommended = min(quotes, key=lambda q: (len(q["missing_items"]), q["eta_min"]))
        reason = f"{recommended['retailer']} has the shorter simulated delivery estimate among options with the fewest missing items."
    else:
        ranked = sorted(quotes, key=lambda q: (len(q["missing_items"]), q["total"]))
        recommended = ranked[0]
        other = quotes[1] if recommended is quotes[0] else quotes[0]
        if len(recommended["missing_items"]) < len(other["missing_items"]):
            reason = f"{recommended['retailer']} has fewer unavailable items in the simulated catalogue."
        elif recommended["total"] < other["total"]:
            reason = f"{recommended['retailer']} has the lower simulated whole-basket total, including fees."
        elif recommended["total"] == other["total"]:
            reason = f"Both baskets have the same simulated total; {recommended['retailer']} is listed first."
        else:
            reason = f"{recommended['retailer']} is the lowest-total option in the simulated catalogue."
    return {
        "source": "simulated",
        "disclaimer": "Demo prices, stock and delivery estimates are simulated, not live retailer data.",
        "platforms": quotes,
        "recommended_platform": recommended["platform"],
        "recommended_retailer": recommended["retailer"],
        "recommendation_reason": reason,
    }

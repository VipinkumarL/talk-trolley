"""Catalogue matching and pack-size equivalence calculations."""
import math
from ..services.normalizer import to_base


def catalogue_options(name: str, platform: str, catalogue: list[dict]) -> list[dict]:
    return [
        product for product in catalogue
        if product["canonical_name"] == name
        and product.get(f"{platform}_in_stock", False)
        and product.get(f"{platform}_price") is not None
    ]


def best_pack_plan(requested: dict, platform: str, catalogue: list[dict]) -> dict | None:
    """Find the lowest-cost in-stock pack combination that covers the requested amount."""
    options = catalogue_options(requested["name"], platform, catalogue)
    if not options:
        return None

    req_qty = float(requested.get("quantity", 1))
    req_unit = requested.get("unit", "pcs")
    req_base, req_dimension = to_base(req_qty, req_unit)
    candidates = []
    for product in options:
        pack_qty, pack_dimension = to_base(float(product["pack_qty"]), product["pack_unit"])
        if req_dimension == pack_dimension:
            pack_count = max(1, math.ceil(req_base / pack_qty - 1e-9))
        elif req_dimension in {"pcs", "packet"}:
            # For count-style requests like "one bread", one retail pack is one item.
            pack_count = max(1, math.ceil(req_qty))
        else:
            continue
        total = round(float(product[f"{platform}_price"]) * pack_count, 2)
        candidates.append((total, pack_count, product))

    if not candidates:
        return None
    total, pack_count, product = min(candidates, key=lambda x: x[0])
    return {
        "name": requested["name"],
        "display_name": product["display_name"],
        "requested_quantity": req_qty,
        "requested_unit": req_unit,
        "brand": product["brand"],
        "pack": f"{product['pack_qty']} {product['pack_unit']}",
        "packs": pack_count,
        "line_total": total,
    }


def resolve_fuzzy_alias(token: str) -> str | None:
    """Resolve a likely English typo to a known catalogue alias; exact matching remains primary."""
    from difflib import get_close_matches
    from ..nlu.lexicon import ALIASES

    token = token.lower().strip()
    if len(token) < 4 or not token.isascii() or not token.isalpha():
        return None
    candidates = [alias for alias in ALIASES if alias.isascii() and alias.isalpha() and len(alias) >= 4]
    matches = get_close_matches(token, candidates, n=1, cutoff=0.84)
    return ALIASES[matches[0]] if matches else None

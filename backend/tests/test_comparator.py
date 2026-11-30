from app.services.comparator import compare_basket
from app.db import CATALOGUE_PATH
import json


def test_comparator_returns_two_simulated_whole_basket_quotes():
    catalogue = json.loads(CATALOGUE_PATH.read_text(encoding="utf-8"))
    result = compare_basket([
        {"name": "milk", "quantity": 1, "unit": "l"},
        {"name": "eggs", "quantity": 10, "unit": "pcs"},
    ], catalogue)
    assert result["source"] == "simulated"
    assert len(result["platforms"]) == 2
    assert all("total" in quote and "delivery_fee" in quote for quote in result["platforms"])
    assert result["recommended_platform"] in {"zepto", "instamart"}

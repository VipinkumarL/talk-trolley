"""Alias and number vocabulary for English, Hindi, Hinglish, Kannada and Kanglish."""
import json
from pathlib import Path

CATALOGUE = Path(__file__).resolve().parents[1] / "data" / "catalogue.json"
_PRODUCTS = json.loads(CATALOGUE.read_text(encoding="utf-8"))

ALIASES: dict[str, str] = {}
for product in _PRODUCTS:
    ALIASES[product["canonical_name"]] = product["canonical_name"]
    for alias in product.get("aliases", []):
        ALIASES[alias.lower()] = product["canonical_name"]
    ALIASES[product["display_name"].lower()] = product["canonical_name"]

NUMBER_WORDS = {
    "a": 1, "an": 1, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
    "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
    "ek": 1, "एक": 1, "do": 2, "दो": 2, "teen": 3, "तीन": 3,
    "char": 4, "chaar": 4, "चार": 4, "paanch": 5, "पांच": 5,
    "छह": 6, "saat": 7, "सात": 7, "आठ": 8, "नौ": 9, "दस": 10,
    "ondu": 1, "ಒಂದು": 1, "eradu": 2, "ಎರಡು": 2, "mooru": 3, "ಮೂರು": 3,
    "naalku": 4, "ನಾಲ್ಕು": 4, "aidu": 5, "ಐದು": 5, "aaru": 6, "ಆರು": 6,
    "elu": 7, "ಏಳು": 7, "entu": 8, "ಎಂಟು": 8, "ombattu": 9, "ಒಂಬತ್ತು": 9,
    "hattu": 10, "ಹತ್ತು": 10,
}

DEFAULT_UNITS = {
    "milk": "l", "curd": "kg", "paneer": "g", "butter": "g", "cheese": "g",
    "bread": "pcs", "eggs": "pcs", "rice": "kg", "atta": "kg", "sugar": "kg",
    "salt": "kg", "oil": "l", "tea": "g", "coffee": "g", "tomato": "kg",
    "onion": "kg", "potato": "kg", "carrot": "kg", "cucumber": "kg", "capsicum": "kg",
    "banana": "kg", "apple": "kg", "orange": "kg", "grapes": "kg", "lemon": "kg",
    "chilli": "g", "ginger": "g", "garlic": "g", "dal": "kg", "oats": "g",
}

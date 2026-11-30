"""Quantity and unit normalization for grocery requests."""
import re
from typing import Tuple

UNIT_ALIASES = {
    "kg": "kg", "kgs": "kg", "kilo": "kg", "kilos": "kg", "kilogram": "kg", "kilograms": "kg",
    "ಗ್ರಾಂ": "g", "gram": "g", "grams": "g", "g": "g",
    "l": "l", "lt": "l", "liter": "l", "litre": "l", "liters": "l", "litres": "l",
    "ಲೀಟರ್": "l", "ಲೀಟರು": "l", "लीटर": "l", "लीटर्स": "l",
    "किलो": "kg", "किलोग्राम": "kg", "ग्राम": "g", "मिलीलीटर": "ml", "पैकेट": "packet",
    "ml": "ml", "milliliter": "ml", "millilitre": "ml", "ಮಿಲಿ": "ml",
    "pc": "pcs", "pcs": "pcs", "piece": "pcs", "pieces": "pcs", "ನಂಬರ್": "pcs",
    "packet": "packet", "packets": "packet", "pack": "packet", "ಪ್ಯಾಕೆಟ್": "packet",
    "dozen": "dozen", "dz": "dozen",
}


def canonical_unit(unit: str | None, default: str = "pcs") -> str:
    if not unit:
        return default
    return UNIT_ALIASES.get(unit.lower().strip(), unit.lower().strip())


def normalize_quantity(quantity: float, unit: str) -> Tuple[float, str]:
    """Normalize large gram/ml values to kg/l while preserving practical quantities."""
    unit = canonical_unit(unit)
    if unit == "g" and quantity >= 1000:
        return round(quantity / 1000, 3), "kg"
    if unit == "ml" and quantity >= 1000:
        return round(quantity / 1000, 3), "l"
    if unit == "dozen":
        return quantity * 12, "pcs"
    return quantity, unit


def to_base(quantity: float, unit: str) -> tuple[float, str]:
    unit = canonical_unit(unit)
    if unit == "kg": return quantity * 1000, "g"
    if unit == "g": return quantity, "g"
    if unit == "l": return quantity * 1000, "ml"
    if unit == "ml": return quantity, "ml"
    if unit == "dozen": return quantity * 12, "pcs"
    return quantity, unit


def convert_script_digits(text: str) -> str:
    table = str.maketrans("०१२३४५६७८९೦೧೨೩೪೫೬೭೮೯", "01234567890123456789")
    return text.translate(table)


def quantity_from_text(text: str, number_words: dict[str, int], default_unit: str = "pcs") -> tuple[float, str]:
    text = convert_script_digits(text.lower())
    number_pattern = r"(?:\d+(?:\.\d+)?|" + "|".join(re.escape(x) for x in sorted(number_words, key=len, reverse=True)) + r")"
    unit_pattern = r"kg|kgs|kilo(?:gram)?s?|g|grams?|l|lt|lit(?:er|re)s?|ml|millilit(?:er|re)s?|pcs?|pieces?|packet|packets|pack|dozen|dz|ಲೀಟರ್|ಮಿಲಿ|ಪ್ಯಾಕೆಟ್|लीटर|लीटर्स|किलो|किलोग्राम|ग्राम|मिलीलीटर|पैकेट"
    match = re.search(rf"(?<!\w)(?P<num>{number_pattern})(?!\w)\s*(?P<unit>{unit_pattern})?", text, flags=re.IGNORECASE)
    if not match:
        return 1.0, default_unit
    token = match.group("num").lower()
    try:
        quantity = float(token)
    except ValueError:
        quantity = float(number_words.get(token, 1))
    unit = canonical_unit(match.group("unit"), default_unit)
    return normalize_quantity(quantity, unit)

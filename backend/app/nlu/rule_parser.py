"""Deterministic multilingual parser. No external model or API key is required."""
import re
from dataclasses import dataclass, asdict
from typing import Optional

from .lexicon import ALIASES, DEFAULT_UNITS, NUMBER_WORDS
from ..services.normalizer import quantity_from_text
from ..services.matcher import resolve_fuzzy_alias


@dataclass
class ParsedItem:
    name: str
    quantity: float = 1.0
    unit: str = "pcs"
    brand: Optional[str] = None
    notes: Optional[str] = None


@dataclass
class ParsedCommand:
    intent: str
    items: list[ParsedItem]
    compare_requested: bool = False
    retailer: Optional[str] = None
    preference: Optional[str] = None
    language: str = "auto"

    def to_dict(self):
        return {"intent": self.intent, "items": [asdict(x) for x in self.items],
                "compare_requested": self.compare_requested, "retailer": self.retailer,
                "preference": self.preference, "language": self.language}


def _split_clauses(text: str) -> list[str]:
    return [x.strip() for x in re.split(r"[,;]|\b(?:and|aur|or)\b|\b(?:mattu|matthu)\b|ಮತ್ತು|और", text, flags=re.IGNORECASE) if x.strip()]


def _matches(clause: str) -> list[tuple[int, int, str]]:
    hits = []
    for alias, canonical in ALIASES.items():
        if not alias:
            continue
        pattern = re.compile(rf"(?<!\w){re.escape(alias)}(?!\w)", re.IGNORECASE)
        for match in pattern.finditer(clause):
            hits.append((match.start(), match.end(), canonical))
    if not hits:
        for word in re.findall(r"[a-zA-Z]{4,}", clause):
            canonical = resolve_fuzzy_alias(word)
            if canonical:
                start = clause.lower().find(word.lower())
                hits.append((start, start + len(word), canonical))
                break
    # Prefer longer aliases and remove overlapping aliases for the same text span.
    hits.sort(key=lambda x: (x[0], -(x[1] - x[0])))
    selected = []
    for hit in hits:
        if not any(hit[0] < old[1] and old[0] < hit[1] for old in selected):
            if not any(old[2] == hit[2] for old in selected):
                selected.append(hit)
    return sorted(selected)


def parse_transcript(transcript: str, language: str = "auto") -> ParsedCommand:
    text = transcript.strip().lower()
    compare_requested = bool(re.search(r"\b(compare|compare again|price|prices|cheapest|best deal|ಹೋಲಿಸು|तुलना)\b", text))
    retailer = "zepto" if "zepto" in text else ("instamart" if "instamart" in text else None)
    preference = "fastest" if re.search(r"\b(fastest|quickest|soonest|fast)\b", text) else ("cheapest" if re.search(r"\b(cheapest|cheap|lowest|save|ಸस्ता|ಸಸ್ತಾ)\b", text) else None)

    clauses = _split_clauses(text)
    parsed_items: list[ParsedItem] = []
    for clause in clauses:
        hits = _matches(clause)
        if not hits:
            continue
        for _, _, canonical in hits:
            qty, unit = quantity_from_text(clause, NUMBER_WORDS, DEFAULT_UNITS.get(canonical, "pcs"))
            parsed_items.append(ParsedItem(name=canonical, quantity=qty, unit=unit))

    remove = bool(re.search(r"\b(remove|delete|drop|take out|ಬೇಡ|ತೆಗೆದುಹಾಕು|हटाओ|निकाल)\b", text))
    update = bool(re.search(r"\b(make|change|update|set|increase|decrease|instead|ಮಾಡು|ಬದಲಾಯಿಸು)\b", text))
    choose = bool(re.search(r"\b(go with|choose|select|pick|use|ಲೆ|ಚುನो|ले लो)\b", text)) or bool(retailer and not parsed_items and not compare_requested)
    confirm = bool(re.search(r"\b(yes|yeah|yep|okay|ok|confirm|continue|ಹೌದು|ಸರಿ|हाँ|हां)\b", text)) and not parsed_items and not compare_requested

    if remove:
        intent = "remove"
    elif update:
        intent = "update"
    elif choose:
        intent = "choose"
    elif confirm:
        intent = "confirm"
    elif parsed_items:
        intent = "add"
    elif compare_requested:
        intent = "compare"
    else:
        intent = "unknown"

    return ParsedCommand(intent, parsed_items, compare_requested, retailer, preference, language)

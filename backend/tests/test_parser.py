from app.nlu.rule_parser import parse_transcript


def test_mixed_kanglish_request():
    parsed = parse_transcript("2 litre doodh, ek bread, 10 eggs, tomato 1 kilo beku")
    assert parsed.intent == "add"
    items = {item.name: (item.quantity, item.unit) for item in parsed.items}
    assert items["milk"] == (2.0, "l")
    assert items["bread"] == (1.0, "pcs")
    assert items["eggs"] == (10.0, "pcs")
    assert items["tomato"] == (1.0, "kg")


def test_remove_and_compare_again():
    parsed = parse_transcript("remove tomatoes and compare again")
    assert parsed.intent == "remove"
    assert parsed.compare_requested is True
    assert [item.name for item in parsed.items] == ["tomato"]


def test_hindi_and_kannada_quantities():
    hindi = parse_transcript("दो लीटर दूध")
    kannada = parse_transcript("ಮೂರು ಲೀಟರ್ ಹಾಲು")
    assert hindi.items[0].quantity == 2
    assert kannada.items[0].quantity == 3


def test_devanagari_script_numerals_and_units():
    parsed = parse_transcript("२ लीटर दूध")
    assert parsed.items[0].quantity == 2
    assert parsed.items[0].unit == "l"


def test_cheapest_choice_is_not_misread_as_new_comparison_command():
    parsed = parse_transcript("go with cheapest")
    assert parsed.intent == "choose"
    assert parsed.preference == "cheapest"


def test_fuzzy_catalogue_match_handles_small_typo():
    parsed = parse_transcript("add tomatto 1 kg")
    assert parsed.items[0].name == "tomato"
    assert parsed.items[0].quantity == 1

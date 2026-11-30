from app.services.normalizer import normalize_quantity, to_base


def test_millilitres_convert_to_litres():
    assert normalize_quantity(1500, "ml") == (1.5, "l")


def test_kilograms_convert_to_grams_for_matching():
    assert to_base(1.25, "kg") == (1250.0, "g")

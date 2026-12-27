import pytest

from billSplitBillCalc import calculateBillAmount, turnTextToDict
from billSplitFunctions import Food, calcByFoodItem, splitEqually


def ocr(rows):
    """Fake OCR output: one bounding box per word, rows 40px apart."""
    words = []
    for i, row in enumerate(rows):
        y = i * 40
        for word in row.split():
            words.append({"text": word, "bounding_box": {"x1": 0, "x2": 0, "y1": y, "y2": y + 28}})
    return words


# the text of docs/sample_receipt.jpg
RECEIPT = ocr([
    "CHICKEN BURRITO $8.79",
    "KIDS MEAL $4.99",
    "LARGE DRINK $2.19",
    "DOMESTIC BEER $4.99",
    "SUBTOTAL: $20.96",
    "TAX: $1.15",
    "BALANCE DUE $22.11",
])


def test_reads_line_items_and_skips_totals_and_tax():
    assert turnTextToDict(RECEIPT) == {
        "CHICKEN BURRITO": 8.79, "KIDS MEAL": 4.99, "LARGE DRINK": 2.19, "DOMESTIC BEER": 4.99,
    }


def test_bill_amount_is_the_subtotal():
    assert calculateBillAmount(RECEIPT) == 20.96


def test_receipt_without_a_total_raises():
    with pytest.raises(ValueError):
        calculateBillAmount(ocr(["COFFEE $3.00"]))


def test_item_split_keeps_cents_and_applies_tax_and_tip():
    shares = calcByFoodItem({Food("Salad", 1, 10.65): {"A", "B"}, Food("Tea", 1, 3.00): {"A"}}, 20)
    assert shares == {"A": 9.99, "B": 6.39}


def test_items_nobody_ate_are_skipped():
    assert calcByFoodItem({Food("Salad", 1, 10.0): set()}, 0) == {}


def test_equal_split_applies_tax_and_tip():
    assert splitEqually(100, 20, 4) == 30.0

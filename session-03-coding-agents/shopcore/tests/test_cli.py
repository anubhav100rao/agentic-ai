from shopcore.cli import main


def test_quote(capsys):
    assert main(["quote", "--customer", "c-002", "--item", "KET-100", "--item", "BOOK-01:1"]) == 0
    out = capsys.readouterr().out
    assert "Quote for Ben (NY)" in out
    assert "TOTAL" in out


def test_bad_coupon_is_reported(capsys):
    assert main(["quote", "--customer", "c-001", "--item", "MUG-001", "--coupon", "NOPE"]) == 1
    assert "coupon NOPE rejected: unknown" in capsys.readouterr().out


def test_stock(capsys):
    assert main(["stock"]) == 0
    out = capsys.readouterr().out
    assert "KET-100" in out
    assert "EBOOK-01" not in out


def test_demo(capsys):
    assert main(["demo"]) == 0
    assert "Dispatched 2 notification(s)" in capsys.readouterr().out

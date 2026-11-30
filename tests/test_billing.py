from tools.billing import evaluate_refund_request, parse_refund_amount


def test_parse_currency_string():
    assert parse_refund_amount("₹2,500") == 2500.0


def test_parse_numeric_amount():
    assert parse_refund_amount(1800) == 1800.0


def test_missing_amount_returns_amount_required(monkeypatch):
    monkeypatch.setenv("REFUND_APPROVAL_THRESHOLD", "3000")
    result = evaluate_refund_request({})
    assert result["refund_amount"] is None
    assert result["refund_status"] == "amount_required"
    assert result["approval_required"] is False


def test_amount_above_demo_threshold_requires_approval(monkeypatch):
    monkeypatch.setenv("REFUND_APPROVAL_THRESHOLD", "3000")
    result = evaluate_refund_request({"refund_amount": "₹5,000"})
    assert result["refund_amount"] == 5000.0
    assert result["approval_required"] is True
    assert result["approval_status"] == "pending"


def test_amount_below_demo_threshold_does_not_require_human_interrupt(monkeypatch):
    monkeypatch.setenv("REFUND_APPROVAL_THRESHOLD", "3000")
    result = evaluate_refund_request({"refund_amount": 1200})
    assert result["approval_required"] is False
    assert result["approval_status"] == "not_required"

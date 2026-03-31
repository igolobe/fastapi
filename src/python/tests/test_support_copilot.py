import sys


def test_support_escalates_security_trigger():
    sys.path.insert(0, "src/python")
    from app.support_policy import evaluate_support_policy

    r = evaluate_support_policy("My account hacked and there are unauthorized transfers")
    assert r.allowed is True
    assert r.escalate is True
    assert r.reason


def test_support_allows_regular_question():
    sys.path.insert(0, "src/python")
    from app.support_policy import evaluate_support_policy

    r = evaluate_support_policy("How do I reset my PIN?")
    assert r.allowed is True
    assert r.escalate is False

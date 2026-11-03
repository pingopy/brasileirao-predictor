from app.model import predict


def test_insufficient_history():
    assert predict([], 'A', 'B') is None


def test_probabilities():
    history = [{'home': 'A', 'away': 'B', 'hg': 1, 'ag': 1}] * 20
    result = predict(history, 'A', 'B')
    assert abs(sum(result.values()) - 1) < 1e-9
    assert all(0 <= value <= 1 for value in result.values())
    assert abs(result['home'] - result['away']) < 1e-9

from math import log
from app.backtest import evaluate, metrics, reference


def history():
    return [{'season': 2025, 'date': '2025-01-01', 'home': 'A', 'away': 'B', 'hg': 1, 'ag': 0} for _ in range(20)]


def target():
    return {'id': 'target', 'season': 2026, 'date': '2026-01-02', 'home': 'C', 'away': 'D', 'hg': 0, 'ag': 1}


def fixed(*args):
    return {'home': 0.5, 'draw': 0.25, 'away': 0.25}


def test_metrics_known_values():
    result = metrics([{'actual': 'away', 'model': fixed()}], 'model')
    assert abs(result['log_loss'] - log(4)) < 1e-12
    assert abs(result['brier_multiclass_sum'] - 0.875) < 1e-12
    assert result['accuracy'] == 0


def test_same_day_excluded():
    seen = []
    def spy(records, *args):
        seen.append(records)
        return fixed()
    report = evaluate(history() + [target(), dict(target(), id='same', home='E')], 2026, '2026-01-03', spy)
    assert report['evaluated'] == 2
    assert all(len(records) == 20 for records in seen)
    assert all(row['history_max_date'] < row['date'] for row in report['predictions'])


def test_cutoff_and_warmup():
    assert evaluate(history() + [target()], 2026, '2026-01-02', fixed)['evaluated'] == 0
    assert evaluate([target()], 2026, '2026-01-03', fixed)['skipped'] == 1
    assert metrics([], 'model') is None


def test_reference_and_future_invariance():
    assert abs(sum(reference(history()).values()) - 1) < 1e-12
    first = evaluate(history() + [target()], 2026, '2026-01-03', fixed)
    future = dict(target(), id='future', date='2026-02-01', hg=9)
    second = evaluate(history() + [target(), future], 2026, '2026-01-03', fixed)
    assert first == second

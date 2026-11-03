from copy import deepcopy
from app.backtest import evaluate
from app.validate import audit


def records():
    past = [{'id': str(i), 'season': 2025, 'date': '2025-01-01', 'home': 'A', 'away': 'B', 'hg': 1, 'ag': 0} for i in range(20)]
    return past + [{'id': 'target', 'season': 2026, 'date': '2026-01-02', 'home': 'A', 'away': 'B', 'hg': 2, 'ag': 1}]


def test_real_model_report_passes_audit():
    data = records()
    report = evaluate(data, 2026, '2026-01-03')
    result = audit(data, report)
    assert result['status'] == 'passed'
    assert result['prior_season_rows'] == 20
    assert report['evaluated'] == 1
    assert abs(sum(report['predictions'][0]['model'].values()) - 1) < 1e-12


def test_real_model_ignores_target_and_same_day_results():
    data = records()
    first = evaluate(data, 2026, '2026-01-03')['predictions'][0]['model']
    changed = deepcopy(data)
    changed[-1]['hg'] = 9
    changed.append(dict(changed[-1], id='same-day', home='C', away='D'))
    report = evaluate(changed, 2026, '2026-01-03')
    assert next(r['model'] for r in report['predictions'] if r['match_id'] == 'target') == first


def test_audit_detects_tampered_history_and_metrics():
    data = records()
    report = evaluate(data, 2026, '2026-01-03')
    report['predictions'][0]['history_max_date'] = '2026-01-02'
    report['model_metrics']['log_loss'] += 0.1
    errors = audit(data, report)['errors']
    assert 'history_mismatch:target' in errors
    assert 'aggregate_metrics_mismatch:model' in errors


def test_audit_detects_missing_predictions():
    data = records()
    report = evaluate(data, 2026, '2026-01-03')
    report['predictions'] = []
    assert 'evaluated_coverage_mismatch' in audit(data, report)['errors']


def test_ascii_json_preserves_accented_names():
    import json
    data = records()
    for row in data:
        row['home'] = 'S\u00e3o Paulo'
    report = evaluate(data, 2026, '2026-01-03')
    result = audit(data, report)
    assert result['suspicious_database_names'] == []
    assert json.loads(json.dumps(result, ensure_ascii=True)) == result

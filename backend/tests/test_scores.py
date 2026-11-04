from copy import deepcopy
from app.model import PreparedPredictor
from app.score_predictions import generate
import pytest


def records():
    history = [dict(id=f'h{i}', season=2025, date='2025-01-01', round=1,
                    home='A', away='B', hg=1, ag=0) for i in range(20)]
    return history + [dict(id='past', season=2026, date='2026-09-01', round=25,
                          home='A', away='B', hg=2, ag=1),
                      dict(id='future', season=2026, date='2026-11-10', round=36,
                           home='A', away='B', hg=None, ag=None)]


def test_scores_have_true_probabilities_and_tail():
    predictor = PreparedPredictor(records()[:20])
    value = predictor.scorelines('A', 'B')
    assert len(value['top_scores']) == 3
    assert all(0 < p['probability'] <= 1 for p in value['top_scores'])
    assert sum(p['probability'] for p in value['top_scores']) < 1
    assert abs(value['covered_probability'] + value['tail_probability'] - 1) < 1e-12
    assert value['top_scores'] == sorted(value['top_scores'], key=lambda p: (-p['probability'], p['home_goals'], p['away_goals']))
    assert abs(sum(predictor.predict('A', 'B').values()) - 1) < 1e-12


def test_insufficient_history_is_not_zero_score():
    assert PreparedPredictor([]).scorelines('A', 'B') is None
    result = generate(records()[20:], 2026, mode='manual', today='2026-11-04')
    assert all(r['prediction'] is None for r in result['results'])
    assert result['metrics']['evaluated_past_games'] == 0


def test_automatic_only_future_and_round_range():
    result = generate(records(), 2026, 36, 38, today='2026-11-04')
    assert [r['id'] for r in result['results']] == ['future']
    assert result['results'][0]['cutoff_date_exclusive_utc'] == '2026-11-04'
    assert result['metrics']['exact_score_accuracy'] is None


def test_historical_target_score_does_not_leak():
    data = records()
    first = generate(data, 2026, 25, 25, 'manual', today='2026-11-04')['results'][0]
    data[20]['hg'] = 9
    data[20]['ag'] = 8
    second = generate(data, 2026, 25, 25, 'manual', today='2026-11-04')['results'][0]
    assert first['prediction'] == second['prediction']
    assert first['history_sha256'] == second['history_sha256']
    assert first['actual_score'] != second['actual_score']
    assert first['history_max_date'] < first['cutoff_date_exclusive_utc']


def test_same_day_and_future_results_do_not_leak():
    data = records()
    before = generate(data, 2026, 25, 25, 'manual', today='2026-11-04')['results'][0]['prediction']
    data += [dict(data[20], id='same-day', home='C'), dict(data[20], id='later', date='2026-10-01')]
    after = generate(data, 2026, 25, 25, 'manual', match_id='past', today='2026-11-04')['results'][0]['prediction']
    assert before == after


def test_manual_cutoff_hides_results_not_yet_available():
    value = generate(records(), 2026, mode='manual', as_of='2026-08-01', today='2026-11-04')
    assert all(r['actual_score'] is None for r in value['results'])
    assert all(r['history_rows'] == 20 for r in value['results'])


def test_inputs_unchanged_and_no_simulated_results_used():
    data = records()
    original = deepcopy(data)
    first = generate(data, 2026, mode='manual', today='2026-11-04')
    assert data == original
    assert first == generate(data, 2026, mode='manual', today='2026-11-04')
    assert first['metrics']['evaluated_past_games'] == 1


@pytest.mark.parametrize('start,end', [(0, 5), (5, 4), (1, 39), (True, 5)])
def test_rejects_invalid_rounds(start, end):
    with pytest.raises(ValueError):
        generate(records(), 2026, start, end, today='2026-11-04')


def test_unknown_game_and_future_cutoff_rejected():
    with pytest.raises(ValueError):
        generate(records(), 2026, mode='manual', match_id='missing', today='2026-11-04')
    with pytest.raises(ValueError):
        generate(records(), 2026, mode='manual', as_of='2026-12-01', today='2026-11-04')


def test_automatic_skips_today_and_cancelled():
    data = records()
    data += [dict(data[-1], id='today', date='2026-11-04'), dict(data[-1], id='cancelled', status='cancelled')]
    result = generate(data, 2026, today='2026-11-04')
    assert [r['id'] for r in result['results']] == ['future']


def test_missing_round_not_coerced_and_previous_seasons_not_targets():
    data = records()
    data.append(dict(data[-1], id='missing-round', round=None))
    result = generate(data, 2026, today='2026-11-04')
    assert [r['id'] for r in result['results']] == ['future']


def test_postponed_round_does_not_define_chronology():
    data = records()
    data[20]['round'] = 38
    result = generate(data, 2026, 36, 36, 'manual', today='2026-11-04')
    assert result['results'][0]['history_rows'] == 21


def test_outside_scope_rejected():
    with pytest.raises(ValueError):
        generate(records(), 2021, today='2026-11-04')


def test_legacy_1x2_regression():
    history = [dict(home="A", away="B", hg=1, ag=0)] * 20
    expected = {'home': 0.9477639941775465, 'draw': 0.04788270665641771, 'away': 0.004353299166035766}
    assert PreparedPredictor(history).predict("A", "B") == pytest.approx(expected, abs=1e-14)

from app.day_previews import today_previews
from app.score_predictions import generate


def records():
    return [dict(id=f'h{i}',season=2025,date='2025-01-01',round=1,home='A',away='B',hg=1,ag=0) for i in range(20)] + [dict(id='today',season=2026,date='2026-11-05',round=34,home='A',away='B',hg=None,ag=None),dict(id='future',season=2026,date='2026-11-06',round=34,home='B',away='A',hg=None,ag=None)]


def test_today_preview_is_separate_and_does_not_use_same_day_results():
    data=records()
    first=today_previews(data,2026,'2026-11-05')
    assert [r['id'] for r in first] == ['today']
    assert first[0]['day_preview'] is True and first[0]['prediction'] is not None
    assert first[0]['history_max_date'] < first[0]['cutoff_date_exclusive_utc']
    data.append(dict(data[0],id='other-today',season=2026,date='2026-11-05',hg=9,ag=9))
    assert first[0]['prediction'] == today_previews(data,2026,'2026-11-05')[0]['prediction']
    assert [r['id'] for r in generate(data,2026,today='2026-11-05')['results']] == ['future']


def test_cancelled_and_yesterday_missing_results_are_not_today_previews():
    data=records()
    data += [dict(data[-1],id='yesterday',date='2026-11-04'),dict(data[-1],id='cancelled',date='2026-11-05',status='cancelled')]
    assert [r['id'] for r in today_previews(data,2026,'2026-11-05')] == ['today']


def test_today_with_actual_score_is_not_previewed_or_used_as_history():
    data=records()
    data[-2].update(hg=0,ag=0)
    assert today_previews(data,2026,'2026-11-05') == []
    result=generate(data,2026,today='2026-11-05')['results']
    assert [r['id'] for r in result] == ['future']
    assert result[0]['history_rows'] == 20

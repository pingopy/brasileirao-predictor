import pytest
from app.profile_reads import summarize


def test_summary_statistics():
    samples = [{'service_ms': value, 'select_count': 1, 'expected_selects': 1} for value in (4, 1, 3, 2, 5)]
    result = summarize(samples)
    assert result['samples'] == 5
    assert result['first_ms'] == 4
    assert result['median_ms'] == 3
    assert result['p95_nearest_rank_ms'] == 5
    assert result['query_count_ok']


def test_summary_detects_unexpected_queries():
    result = summarize([{'service_ms': 1, 'select_count': 3, 'expected_selects': 2}])
    assert not result['query_count_ok']


def test_summary_rejects_empty_samples():
    with pytest.raises(ValueError):
        summarize([])

import importlib.util
import json
from pathlib import Path
from unittest.mock import patch
import pytest
from app.scope import get_seasons, season_paths, validate_season


def test_rolling_window():
    assert get_seasons(2026) == (2022, 2023, 2024, 2025, 2026)
    assert get_seasons(2027) == (2023, 2024, 2025, 2026, 2027)
    assert get_seasons(2028) == (2024, 2025, 2026, 2027, 2028)


def test_year_is_resolved_on_each_call():
    with patch('app.scope.current_year', side_effect=[2026, 2027]):
        assert get_seasons()[0] == 2022
        assert get_seasons()[0] == 2023


@pytest.mark.parametrize('value', [2020, 2021, 2027, '2022', True, 2022.0])
def test_rejects_invalid_seasons(value):
    with pytest.raises(ValueError):
        validate_season(value, 2026)


@pytest.mark.parametrize('value', [True, '2027', 2027.0, 4, 10000])
def test_rejects_invalid_reference_year(value):
    with pytest.raises(ValueError):
        get_seasons(value)


def test_paths_do_not_create_directories(tmp_path):
    root = tmp_path / 'dataset'
    paths = season_paths(root, 2022, 2026)
    assert paths == {k: root / '2022' / k for k in ('raw', 'processed', 'reports')}
    assert not root.exists()


def test_old_season_leaves_active_window():
    with pytest.raises(ValueError):
        validate_season(2022, 2027)
    assert validate_season(2027, 2027) == 2027

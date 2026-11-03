from pathlib import Path
import pytest
from app.scope import SEASONS, season_paths, validate_season


def test_scope_has_five_seasons():
    assert SEASONS == (2022, 2023, 2024, 2025, 2026)


@pytest.mark.parametrize('value', [2020, 2021, 2027, '2022', True, 2022.0])
def test_rejects_invalid_seasons(value):
    with pytest.raises(ValueError):
        validate_season(value)


def test_paths_do_not_create_directories(tmp_path):
    root = tmp_path / 'dataset'
    paths = season_paths(root, 2022)
    assert paths == {k: root / '2022' / k for k in ('raw', 'processed', 'reports')}
    assert not root.exists()

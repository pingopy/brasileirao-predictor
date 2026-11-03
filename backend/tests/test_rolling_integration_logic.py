"""Testes unitarios isolados: nao executam banco, HTTP nem consultas externas."""
import ast
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import Mock
import pytest

ROOT = Path(__file__).resolve().parents[2]


def load_function(path, name, namespace):
    tree = ast.parse(path.read_text(encoding='utf-8'))
    node = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == name)
    node.decorator_list = []
    exec(compile(ast.Module(body=[node], type_ignores=[]), str(path), 'exec'), namespace)
    return namespace[name]


@pytest.mark.parametrize('year', [2026, 2027, 2028])
def test_scope_returns_rolling_seasons(year):
    ns = {'get_seasons': lambda: tuple(range(year - 4, year + 1))}
    scope = load_function(ROOT / 'backend/app/main.py', 'scope', ns)
    assert scope() == {'seasons': list(range(year - 4, year + 1)),
                       'current_season': year, 'history_seasons': list(range(year - 4, year))}


@pytest.mark.parametrize('year', [2026, 2027])
def test_matches_default_is_current_year(year):
    ns = {'get_seasons': lambda: tuple(range(year - 4, year + 1)),
          'Query': lambda value, **kwargs: value, 'validate_season': Mock(),
          'read_matches': Mock(return_value={'matches': []}), 'engine': object(),
          'v12': Mock(enabled=Mock(return_value=False)),
          'Match': object(), 'datetime': datetime, 'timezone': timezone}
    matches = load_function(ROOT / 'backend/app/main.py', 'matches', ns)
    assert matches() == {'matches': []}
    assert ns['read_matches'].call_args.args[2] == year
    ns['validate_season'].assert_called_once_with(year, year)


@pytest.mark.parametrize('year', [2026, 2027])
def test_cycle_refreshes_current_and_history_without_presence_shortcut(year):
    path = ROOT / 'collector/worker.py'
    if not path.exists():
        pytest.skip('Executar no checkout: collector nao integra a imagem backend')
    ns = {'get': Mock(return_value={'seasons': list(range(year - 4, year + 1)), 'current_season': year}),
          'update': Mock(), 'collect': Mock(return_value=380)}
    cycle = load_function(path, 'sync_cycle', ns)
    assert len(cycle()) == 5
    assert [call.args[0] for call in ns['collect'].call_args_list] == list(range(year, year - 5, -1))
    ns['get'].assert_called_once_with('/scope')


def test_cycle_rejects_invalid_scope_before_collection():
    path = ROOT / 'collector/worker.py'
    if not path.exists():
        pytest.skip('Executar no checkout')
    ns = {'get': Mock(return_value={'seasons': [2026], 'current_season': 2026}),
          'collect': Mock(), 'update': Mock()}
    cycle = load_function(path, 'sync_cycle', ns)
    with pytest.raises(ValueError):
        cycle()
    ns['collect'].assert_not_called()

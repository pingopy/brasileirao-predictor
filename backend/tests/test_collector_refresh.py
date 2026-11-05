import ast
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock
import pytest

PATH = Path(__file__).resolve().parents[2] / 'collector' / 'worker.py'


def load_collect(namespace):
    if not PATH.exists():
        pytest.skip('Executar no checkout completo: collector nao integra a imagem api')
    tree = ast.parse(PATH.read_text(encoding='utf-8'))
    node = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'collect')
    exec(compile(ast.Module(body=[node], type_ignores=[]), str(PATH), 'exec'), namespace)
    return namespace['collect']


@pytest.mark.parametrize('failure', ['fetch', 'import', 'none'])
def test_collect_preserves_previous_file_and_reports_phase(tmp_path, failure):
    path = tmp_path / 'schedule-2026.csv'
    path.write_text('previous')
    seen = []
    def popen(arguments, **kwargs):
        code = arguments[2]
        assert 'headless=False' in code and 'no_cache=True' in code
        compile(code, '<collector-fetch>', 'exec')
        Path(arguments[-1]).write_text('new-calendar')
        return SimpleNamespace(pid=123, wait=lambda **kwargs: 1 if failure == 'fetch' else 0)
    upload = Mock(side_effect=ValueError('invalid calendar')) if failure == 'import' else Mock(return_value={'imported':380})
    ns = {'ROOT':tmp_path, 'subprocess':SimpleNamespace(Popen=popen), 'sys':SimpleNamespace(executable='python'),
          'update':lambda **values:seen.append(values), 'upload':upload,
          'os':SimpleNamespace(killpg=Mock()), 'signal':SimpleNamespace(SIGKILL=9)}
    collect = load_collect(ns)
    if failure == 'none':
        assert collect(2026) == 380
        assert path.read_text() == 'new-calendar'
        assert seen[-1]['phase'] == 'idle'
    else:
        with pytest.raises((ValueError,RuntimeError)):
            collect(2026)
        assert path.read_text() == 'previous'
        assert seen[-1]['phase'] == ('fetch' if failure == 'fetch' else 'import')
    assert not path.with_suffix('.tmp').exists()
    if failure == 'fetch':
        upload.assert_not_called()

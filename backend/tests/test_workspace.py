import importlib.util
from pathlib import Path
import pytest

path = Path(__file__).resolve().parents[2] / 'tools' / 'initialize_workspace.py'


@pytest.fixture
def workspace():
    if not path.exists():
        pytest.skip('Tools nao sao copiados para a imagem backend; executar este teste no checkout local')
    spec = importlib.util.spec_from_file_location('workspace_initializer', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_workspace_is_read_only_by_default(workspace, tmp_path):
    root = tmp_path / 'dataset'
    assert workspace.initialize(root)['mode'] == 'plan'
    assert not root.exists()


def test_workspace_is_idempotent(workspace, tmp_path):
    root = tmp_path / 'dataset'
    workspace.initialize(root, True)
    original = root / '2022' / 'raw' / 'keep.csv'
    original.write_text('original')
    workspace.initialize(root, True)
    assert original.read_text() == 'original'
    assert len(list(root.glob('*/*'))) == 15


def test_workspace_rejects_conflicting_configuration(workspace, tmp_path):
    root = tmp_path / 'dataset'
    workspace.initialize(root, True)
    (root / 'workspace.json').write_text('{}')
    with pytest.raises(ValueError):
        workspace.initialize(root, True)


def test_workspace_rejects_repository_directory(workspace):
    repository = Path(workspace.__file__).resolve().parents[1]
    with pytest.raises(ValueError):
        workspace.initialize(repository / 'data')

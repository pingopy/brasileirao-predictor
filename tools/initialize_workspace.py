import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'backend'))
from app.scope import SEASONS, season_paths


def initialize(root, apply=False):
    root = Path(root).expanduser().resolve()
    repository = Path(__file__).resolve().parents[1]
    if root == repository or repository in root.parents:
        raise ValueError('Escolha uma pasta de dados fora do repositorio')
    marker = root / 'workspace.json'
    expected = {'format': 1, 'seasons': list(SEASONS), 'competition': 'BRA-Serie A'}
    if marker.exists() and json.loads(marker.read_text(encoding='utf-8')) != expected:
        raise ValueError('Workspace existente tem configuracao diferente; nada alterado')
    paths = [p for year in SEASONS for p in season_paths(root, year).values()]
    if apply:
        for path in paths:
            path.mkdir(parents=True, exist_ok=True)
        if not marker.exists():
            with marker.open('x', encoding='utf-8') as handle:
                json.dump(expected, handle, ensure_ascii=True, indent=2)
    return {'mode': 'applied' if apply else 'plan', 'root': str(root), 'directories': [str(p) for p in paths]}


def main():
    parser = argparse.ArgumentParser(description='Cria pastas vazias; nao move nem baixa arquivos.')
    parser.add_argument('--root', type=Path, default=Path.home() / 'brasileirao-data' / 'v1.2')
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    print(json.dumps(initialize(args.root, args.apply), indent=2))


if __name__ == '__main__':
    main()

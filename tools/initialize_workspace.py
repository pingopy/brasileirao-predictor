import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'backend'))
from app.scope import COMPETITION, get_seasons, season_paths


def initialize(root, apply=False, reference_year=None):
    root = Path(root).expanduser().resolve()
    repository = Path(__file__).resolve().parents[1]
    if root == repository or repository in root.parents:
        raise ValueError('Escolha uma pasta de dados fora do repositorio')
    seasons = get_seasons(reference_year)
    marker = root / 'workspace.json'
    expected = {'format': 1, 'seasons': list(seasons), 'competition': COMPETITION}
    if marker.exists():
        existing = json.loads(marker.read_text(encoding='utf-8'))
        old = existing.get('seasons') if isinstance(existing, dict) else None
        valid = (
            isinstance(existing, dict)
            and set(existing) == set(expected)
            and type(existing.get('format')) is int
            and existing['format'] == 1
            and existing.get('competition') == COMPETITION
            and isinstance(old, list) and len(old) == 5
            and all(type(year) is int for year in old)
            and 1 <= old[0] <= 9995
            and old == list(range(old[0], old[0] + 5))
            and old[-1] <= seasons[-1]
        )
        if not valid:
            raise ValueError('Workspace existente tem configuracao diferente; nada alterado')
    paths = [p for year in seasons for p in season_paths(root, year, seasons[-1]).values()]
    if apply:
        for path in paths:
            path.mkdir(parents=True, exist_ok=True)
        temporary = marker.with_suffix('.tmp')
        temporary.write_text(json.dumps(expected, ensure_ascii=True, indent=2), encoding='utf-8')
        temporary.replace(marker)
    return {'mode': 'applied' if apply else 'plan', 'root': str(root), 'directories': [str(p) for p in paths]}


def main():
    parser = argparse.ArgumentParser(description='Cria pastas da janela movel; nao move, apaga ou baixa arquivos. Executar sem concorrencia.')
    parser.add_argument('--root', type=Path, default=Path.home() / 'brasileirao-data' / 'v1.2')
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    print(json.dumps(initialize(args.root, args.apply), indent=2))


if __name__ == '__main__':
    main()

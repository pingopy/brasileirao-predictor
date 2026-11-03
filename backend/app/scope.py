from pathlib import Path

SEASONS = tuple(range(2022, 2027))
COMPETITION = 'BRA-Serie A'


def validate_season(value):
    if type(value) is not int or value not in SEASONS:
        raise ValueError('Temporada deve ser um inteiro entre 2022 e 2026')
    return value


def season_paths(root, season):
    season = validate_season(season)
    base = Path(root).expanduser().resolve() / str(season)
    return {name: base / name for name in ('raw', 'processed', 'reports')}

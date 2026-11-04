from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

COMPETITION = 'BRA-Serie A'
HISTORY_YEARS = 4
TIMEZONE = ZoneInfo('America/Sao_Paulo')


def current_year():
    return datetime.now(TIMEZONE).year


def get_seasons(reference_year=None):
    year = current_year() if reference_year is None else reference_year
    if type(year) is not int or not HISTORY_YEARS < year <= 9999:
        raise ValueError('Ano de referencia invalido')
    return tuple(range(year - HISTORY_YEARS, year + 1))


# Compatibilidade com consumidores antigos; novos fluxos devem chamar get_seasons().
SEASONS = get_seasons()


def validate_season(value, reference_year=None):
    seasons = get_seasons(reference_year)
    if type(value) is not int or value not in seasons:
        raise ValueError(f'Temporada deve ser um inteiro entre {seasons[0]} e {seasons[-1]}')
    return value


def season_paths(root, season, reference_year=None):
    season = validate_season(season, reference_year)
    base = Path(root).expanduser().resolve() / str(season)
    return {name: base / name for name in ('raw', 'processed', 'reports')}

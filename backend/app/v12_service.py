"""Persistencia e leitura v1.2; sem migracoes automaticas nem fallback silencioso."""
import os
from sqlalchemy import text
from .import_v12 import import_document
from .model import MODEL_VERSION, PreparedPredictor
from .scope import get_seasons, validate_season


def enabled():
    value = os.environ.get('DATA_BACKEND', 'legacy')
    if value not in ('legacy', 'v12'):
        raise ValueError('DATA_BACKEND deve ser legacy ou v12')
    return value == 'v12'


def check_schema(engine):
    with engine.connect() as connection:
        version = connection.execute(text('SELECT max(version) FROM predictor_v12.schema_migrations')).scalar_one()
    if version != 2:
        raise RuntimeError('Schema v1.2 exige migracoes 001 e 002 revisadas e aplicadas')


def persist(engine, raw):
    connection = engine.raw_connection()
    try:
        return import_document(connection.driver_connection, raw)
    finally:
        connection.close()


def parameters(season, limit, offset):
    years = get_seasons()
    season = years[-1] if season is None else season
    validate_season(season, years[-1])
    if type(limit) is not int or not 1 <= limit <= 500 or type(offset) is not int or offset < 0:
        raise ValueError('Paginacao invalida')
    return {'season': season, 'first': years[0], 'limit': limit + 1, 'offset': offset}


def match_payload(row):
    return {'id': str(row['id']), 'season': row['season'], 'date': row['match_date'].isoformat(),
            'time': None, 'round': row['round'], 'home': row['home'], 'away': row['away'],
            'hg': row['home_goals'], 'ag': row['away_goals'], 'source_id': row['source_match_id'],
            'status': row['status'], 'probabilities': None}


MATCH_SELECT = ('SELECT m.*, h.name AS home, a.name AS away FROM predictor_v12.matches m '
                'JOIN predictor_v12.teams h ON h.id=m.home_team_id '
                'JOIN predictor_v12.teams a ON a.id=m.away_team_id ')


def matches(engine, season, today, limit=500, offset=0, include_predictions=True):
    params = parameters(season, limit, offset)
    params['today'] = today
    bind = engine.execution_options(isolation_level='REPEATABLE READ')
    with bind.connect() as connection:
        rows = list(connection.execute(text(MATCH_SELECT +
                    "WHERE m.competition='BRA-Serie A' AND m.season=:season "
                    'ORDER BY m.match_date,h.name,m.id LIMIT :limit OFFSET :offset'), params).mappings())
        selected = [match_payload(row) for row in rows[:limit]]
        needs_history = include_predictions and any(m['status'] == 'scheduled' and m['date'] >= today for m in selected)
        history = []
        if needs_history:
            history = [match_payload(row) for row in connection.execute(text(MATCH_SELECT +
                       "WHERE m.competition='BRA-Serie A' AND m.season BETWEEN :first AND :season "
                       "AND m.match_date < CAST(:today AS date) AND m.status='finished'"), params).mappings()]
    predictor = PreparedPredictor(history) if needs_history else None
    for item in selected:
        if predictor is not None and item['status'] == 'scheduled' and item['date'] >= today:
            item['probabilities'] = predictor.predict(item['home'], item['away'])
            item['history_rows'] = len(history)
            item['cutoff_date_exclusive_utc'] = today
    return {'matches': selected, 'model_version': MODEL_VERSION, 'experimental': True,
            'pagination': {'limit': limit, 'offset': offset, 'has_more': len(rows) > limit},
            'predictions_included': include_predictions, 'storage': 'predictor_v12'}


def players(engine, season=None, limit=500, offset=0):
    params = parameters(season, limit, offset)
    with engine.connect() as connection:
        rows = list(connection.execute(text(
            'SELECT p.id,p.name,p.source,p.source_player_id,s.season,t.name AS team,'
            's.team_id,s.metrics,s.provenance FROM predictor_v12.player_season_stats s '
            'JOIN predictor_v12.players p ON p.id=s.player_id '
            'JOIN predictor_v12.teams t ON t.id=s.team_id '
            "WHERE s.competition='BRA-Serie A' AND s.season=:season "
            'ORDER BY p.name,p.id,s.team_id LIMIT :limit OFFSET :offset'), params).mappings())
    return {'players': [dict(row) for row in rows[:limit]], 'season': params['season'],
            'pagination': {'limit': limit, 'offset': offset, 'has_more': len(rows) > limit},
            'storage': 'predictor_v12'}

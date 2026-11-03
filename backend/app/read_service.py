from sqlalchemy import select
from sqlalchemy.orm import Session
from .model import MODEL_VERSION, PreparedPredictor
from .scope import get_seasons, validate_season


def read_matches(engine, match, season, today, limit=500, offset=0, include_predictions=True):
    seasons = get_seasons()
    validate_season(season, seasons[-1])
    if type(limit) is not int or not 1 <= limit <= 500 or type(offset) is not int or offset < 0:
        raise ValueError('Paginacao invalida')
    payload = match.payload
    season_column = payload['season'].as_integer()
    date_column = payload['date'].as_string()
    statement = (select(match.id, payload).where(season_column == season)
                 .order_by(date_column, payload['home'].as_string(), match.id)
                 .limit(limit + 1).offset(offset))
    bind = engine.execution_options(isolation_level='REPEATABLE READ') if engine.dialect.name == 'postgresql' else engine
    history = []
    with Session(bind) as session:
        result = session.execute(statement).all()
        selected = [dict(row[1], id=row[0]) for row in result[:limit]]
        needs_history = include_predictions and any(m['hg'] is None and m['date'] >= today for m in selected)
        if needs_history:
            history_statement = (select(payload).where(
                season_column.between(seasons[0], season), date_column < today,
                payload['hg'].as_integer().is_not(None), payload['ag'].as_integer().is_not(None)))
            history = list(session.scalars(history_statement))
    predictor = PreparedPredictor(history) if needs_history else None
    for item in selected:
        item['probabilities'] = None
        if predictor is not None and item['hg'] is None and item['date'] >= today:
            item['probabilities'] = predictor.predict(item['home'], item['away'])
            item['history_rows'] = len(history)
            item['cutoff_date_exclusive_utc'] = today
    return {'matches': selected, 'model_version': MODEL_VERSION, 'experimental': True,
            'pagination': {'limit': limit, 'offset': offset, 'has_more': len(result) > limit},
            'predictions_included': include_predictions}

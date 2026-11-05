from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import JSONResponse
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from . import score_api
from .scope import SEASONS, validate_season
from .score_predictions import generate
from .day_previews import today_previews


def create_dashboard_router(engine, match):
    router = APIRouter(tags=['Placares no dashboard'])

    @router.get('/predictions/dashboard')
    def dashboard(season: int | None = Query(None)):
        today = score_api.today_utc()
        season = int(today[:4]) if season is None else season
        try:
            validate_season(season)
            statement = select(match.id, match.payload).where(
                match.payload['season'].as_integer().between(max(SEASONS[0], season - 4), season)
            ).order_by(match.id).limit(10001)
            with engine.connect() as connection:
                rows = connection.execute(statement).all()
            if len(rows) > 10000:
                raise ValueError('Base excede limite seguro de 10000 jogos')
            records = [dict(payload, id=key) for key, payload in rows]
            result = generate(records, season, today=today)
            result['results'] = sorted(today_previews(records, season, today) + result['results'],
                                       key=lambda row: (row['date'], row['home'], row['id']))
            result['mode'] = 'dashboard'
            result['warning'] = ('Jogos de hoje sao previas sem confirmacao de inicio ou encerramento. '
                                 'Nenhum resultado de hoje e usado no historico. A base pode estar desatualizada.')
            return JSONResponse(result, headers={'Cache-Control': 'no-store'})
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from exc
        except SQLAlchemyError as exc:
            raise HTTPException(503, 'Banco indisponivel para consultar placares') from exc

    return router

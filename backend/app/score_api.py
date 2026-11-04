from datetime import datetime, timezone
from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from .scope import SEASONS, validate_season
from .score_predictions import generate


class SimulationRequest(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True)
    season: int
    round_start: int = Field(default=1, ge=1, le=38)
    round_end: int = Field(default=38, ge=1, le=38)
    as_of: str | None = None
    match_id: str | None = Field(default=None, min_length=1, max_length=128)


def today_utc():
    return datetime.now(timezone.utc).date().isoformat()


def create_router(engine, match):
    router = APIRouter(tags=['Placares experimentais'])

    def run(season, start, end, mode, as_of=None, match_id=None):
        today = today_utc()
        season = int(today[:4]) if season is None else season
        try:
            validate_season(season)
            if start > end:
                raise ValueError('Rodada inicial maior que a final')
            statement = select(match.id, match.payload).where(
                match.payload['season'].as_integer().between(max(SEASONS[0], season - 4), season)
            ).order_by(match.id).limit(10001)
            with engine.connect() as connection:
                rows = connection.execute(statement).all()
            if len(rows) > 10000:
                raise ValueError('Base excede limite seguro de 10000 jogos; refine a fonte')
            records = [dict(payload, id=key) for key, payload in rows]
            result = generate(records, season, start, end, mode, as_of, match_id, today)
            return JSONResponse(result, headers={'Cache-Control': 'no-store'})
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from exc
        except SQLAlchemyError as exc:
            raise HTTPException(503, 'Banco indisponivel para consultar placares') from exc

    @router.get('/predictions/options')
    def options():
        year = int(today_utc()[:4])
        return JSONResponse({'seasons': list(SEASONS), 'default_season': year if year in SEASONS else SEASONS[-1],
                             'round_min': 1, 'round_max': 38}, headers={'Cache-Control': 'no-store'})

    @router.get('/predictions/scores')
    def automatic(season: int | None = Query(None), round_start: int = Query(1, ge=1, le=38),
                  round_end: int = Query(38, ge=1, le=38)):
        return run(season, round_start, round_end, 'automatic')

    @router.post('/simulations/scores')
    def simulate(body: SimulationRequest):
        return run(body.season, body.round_start, body.round_end, 'manual', body.as_of, body.match_id)

    return router

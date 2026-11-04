import csv
import hashlib
import io
import os
import re
from contextlib import asynccontextmanager
from datetime import date, datetime, timezone

from fastapi import FastAPI, File, HTTPException, Query, UploadFile
from sqlalchemy import JSON, Column, String, create_engine, select, text
from sqlalchemy.orm import Session, declarative_base
from psycopg import Error as DatabaseError, IntegrityError

from .model import MODEL_VERSION, predict
from .read_service import read_matches
from .scope import get_seasons, validate_season
from . import v12_service as v12

engine = create_engine(os.environ['DATABASE_URL'], pool_pre_ping=True)
Base = declarative_base()
ALIASES = {'Red Bull Bragantino': 'RB Bragantino', 'Athletico–PR': 'Athletico-PR', 'Botafogo–RJ': 'Botafogo-RJ'}


class Match(Base):
    __tablename__ = 'matches'
    id = Column(String(64), primary_key=True)
    payload = Column(JSON, nullable=False)


@asynccontextmanager
async def lifespan(app):
    if v12.enabled():
        v12.check_schema(engine)
    else:
        Base.metadata.create_all(engine)
    yield


app = FastAPI(title='Brasileirao Predictor', version='0.1.0', lifespan=lifespan)


def team(value):
    value = value.strip()
    if not value:
        raise ValueError('Clube vazio')
    return ALIASES.get(value, value)


def normalize(row):
    if row['league'] != 'BRA-Serie A':
        raise ValueError('Competicao diferente de BRA-Serie A')
    season = validate_season(int(row['season']))
    day = date.fromisoformat(row['date'])
    if day.year != season:
        raise ValueError('Data fora da temporada')
    home, away = team(row['home_team']), team(row['away_team'])
    if home == away:
        raise ValueError('Clubes iguais')
    score = row['score'].strip()
    goals = re.fullmatch(r'(\d+)[–-](\d+)', score) if score else None
    if score and not goals:
        raise ValueError('Placar invalido')
    key = hashlib.sha256(f'{season}|{home}|{away}'.encode()).hexdigest()
    return key, {'season': season, 'date': day.isoformat(), 'time': row.get('time') or None,
                 'round': int(row['week']), 'home': home, 'away': away,
                 'hg': int(goals[1]) if goals else None, 'ag': int(goals[2]) if goals else None,
                 'source_id': row.get('game_id') or None}


@app.get('/health')
def health():
    with engine.connect() as connection:
        connection.execute(text('SELECT 1'))
    return {'status': 'ok'}


@app.get('/scope')
def scope():
    seasons = get_seasons()
    return {'seasons': list(seasons), 'current_season': seasons[-1],
            'history_seasons': list(seasons[:-1])}


@app.post('/imports/normalized')
async def import_normalized(file: UploadFile = File(...)):
    if not v12.enabled():
        raise HTTPException(409, 'Importacao normalizada exige DATA_BACKEND=v12 e schema preparado')
    raw = await file.read(5_000_001)
    if len(raw) > 5_000_000:
        raise HTTPException(413, 'JSON limitado a 5 MB')
    try:
        return v12.persist(engine, raw)
    except (ValueError, TypeError, KeyError, AttributeError, UnicodeError) as exc:
        raise HTTPException(422, 'Documento normalizado invalido; revise IDs, campos e temporada') from exc
    except IntegrityError as exc:
        raise HTTPException(409, 'Conflito de identidade ou restricao; lote revertido') from exc
    except DatabaseError as exc:
        raise HTTPException(503, 'Persistencia indisponivel; verifique schema e logs locais') from exc


@app.post('/imports/schedule')
async def import_schedule(file: UploadFile = File(...)):
    if v12.enabled():
        raise HTTPException(409, 'CSV legado nao entra no novo schema; use /imports/normalized com IDs verificados')
    raw = await file.read(5_000_001)
    if len(raw) > 5_000_000:
        raise HTTPException(413, 'CSV limitado a 5 MB')
    try:
        reader = csv.DictReader(io.StringIO(raw.decode('utf-8-sig')))
        required = {'league', 'season', 'date', 'week', 'home_team', 'away_team', 'score'}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError('Cabecalho do calendario soccerdata ausente')
        records = [normalize(row) for row in reader]
        if not records or len(records) > 5000:
            raise ValueError('Quantidade de registros invalida')
        if len({key for key, _ in records}) != len(records):
            raise ValueError('Confronto repetido no arquivo')
    except (ValueError, TypeError, KeyError, UnicodeError, csv.Error) as exc:
        raise HTTPException(422, str(exc)) from exc
    digest = hashlib.sha256(raw).hexdigest()
    imported_at = datetime.now(timezone.utc).isoformat()
    with Session(engine) as session, session.begin():
        for key, payload in records:
            existing = session.get(Match, key)
            if existing and existing.payload['hg'] is not None and payload['hg'] is None:
                payload['hg'], payload['ag'] = existing.payload['hg'], existing.payload['ag']
            payload.update({'source_hash': digest, 'imported_at': imported_at})
            session.merge(Match(id=key, payload=payload))
    return {'imported': len(records), 'source_hash': digest}


@app.get('/players')
def players(season: int | None = Query(None), limit: int = Query(500, ge=1, le=500),
            offset: int = Query(0, ge=0)):
    if not v12.enabled():
        raise HTTPException(409, 'Cadastro de jogadores exige DATA_BACKEND=v12')
    try:
        return v12.players(engine, season, limit, offset)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc


@app.get('/matches')
def matches(season: int | None = Query(None),
            limit: int = Query(500, ge=1, le=500),
            offset: int = Query(0, ge=0),
            include_predictions: bool = Query(True)):
    seasons = get_seasons()
    season = seasons[-1] if season is None else season
    try:
        validate_season(season, seasons[-1])
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    today = datetime.now(timezone.utc).date().isoformat()
    if v12.enabled():
        return v12.matches(engine, season, today, limit, offset, include_predictions)
    return read_matches(engine, Match, season, today, limit, offset, include_predictions)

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

from .model import MODEL_VERSION, predict

engine = create_engine(os.environ['DATABASE_URL'], pool_pre_ping=True)
Base = declarative_base()
ALIASES = {'Red Bull Bragantino': 'RB Bragantino', 'Athletico–PR': 'Athletico-PR', 'Botafogo–RJ': 'Botafogo-RJ'}


class Match(Base):
    __tablename__ = 'matches'
    id = Column(String(64), primary_key=True)
    payload = Column(JSON, nullable=False)


@asynccontextmanager
async def lifespan(app):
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
    season = int(row['season'])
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


@app.post('/imports/schedule')
async def import_schedule(file: UploadFile = File(...)):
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


@app.get('/matches')
def matches(season: int = Query(2026, ge=2000, le=2100)):
    with Session(engine) as session:
        records = [dict(m.payload, id=m.id) for m in session.scalars(select(Match))]
    today = datetime.now(timezone.utc).date().isoformat()
    selected = sorted((m for m in records if m['season'] == season), key=lambda m: (m['date'], m['home']))
    for match in selected:
        match['probabilities'] = None
        if match['hg'] is None and match['date'] >= today:
            cutoff = min(today, match['date'])
            history = [m for m in records if m['hg'] is not None and m['date'] < cutoff and m['season'] <= season]
            match['probabilities'] = predict(history, match['home'], match['away'])
            match['history_rows'] = len(history)
            match['cutoff_date_exclusive_utc'] = cutoff
    return {'matches': selected, 'model_version': MODEL_VERSION, 'experimental': True}

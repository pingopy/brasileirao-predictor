import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import JSON, Column, MetaData, String, Table, create_engine, select
from sqlalchemy.pool import StaticPool
from app import score_api


@pytest.fixture
def client(monkeypatch):
    engine = create_engine('sqlite://', connect_args={'check_same_thread': False}, poolclass=StaticPool)
    metadata = MetaData()
    table = Table('matches', metadata, Column('id', String, primary_key=True), Column('payload', JSON, nullable=False))
    metadata.create_all(engine)
    columns = type('Columns', (), {'id': table.c.id, 'payload': table.c.payload})
    rows = [{'id': f'h{i}', 'payload': {'season': 2025, 'round': 1, 'date': '2025-01-01',
            'home': 'A', 'away': 'B', 'hg': 1, 'ag': 0}} for i in range(20)]
    rows += [{'id': 'past', 'payload': {'season': 2026, 'round': 25, 'date': '2026-09-01',
              'home': 'A', 'away': 'B', 'hg': 2, 'ag': 1}},
             {'id': 'future', 'payload': {'season': 2026, 'round': 36, 'date': '2026-11-10',
              'home': 'A', 'away': 'B', 'hg': None, 'ag': None}}]
    with engine.begin() as connection:
        connection.execute(table.insert(), rows)
    monkeypatch.setattr(score_api, 'today_utc', lambda: '2026-11-04')
    app = FastAPI()
    app.include_router(score_api.create_router(engine, columns))
    with TestClient(app) as test_client:
        yield test_client, engine, table
    engine.dispose()


def test_automatic_endpoint_and_options(client):
    api, _, _ = client
    assert api.get('/predictions/options').json()['seasons'] == [2022, 2023, 2024, 2025, 2026]
    result = api.get('/predictions/scores?season=2026&round_start=36&round_end=38')
    assert result.status_code == 200
    assert result.headers['cache-control'] == 'no-store'
    assert [r['id'] for r in result.json()['results']] == ['future']
    assert len(result.json()['results'][0]['prediction']['top_scores']) == 3


def test_manual_is_read_only_and_supports_single_game(client):
    api, engine, table = client
    with engine.connect() as connection:
        before = connection.execute(select(table)).all()
    result = api.post('/simulations/scores', json={'season': 2026, 'round_start': 25, 'round_end': 25, 'match_id': 'past'})
    assert result.status_code == 200
    row = result.json()['results'][0]
    assert row['actual_score'] == [2, 1]
    assert row['cutoff_date_exclusive_utc'] == '2026-09-01'
    assert row['history_rows'] == 20
    with engine.connect() as connection:
        assert connection.execute(select(table)).all() == before


@pytest.mark.parametrize('body', [{'season': True}, {'season': 2021},
    {'season': 2026, 'round_start': 37, 'round_end': 2},
    {'season': 2026, 'as_of': '2027-01-01'}, {'season': 2026, 'match_id': 'missing'},
    {'season': 2026, 'unexpected': 1}, {'season': 2026, 'as_of': 'bad-date'}])
def test_manual_invalid_requests(client, body):
    assert client[0].post('/simulations/scores', json=body).status_code == 422


def test_invalid_automatic_rounds(client):
    assert client[0].get('/predictions/scores?season=2026&round_start=0').status_code == 422
    assert client[0].get('/predictions/scores?season=2026&round_start=38&round_end=1').status_code == 422

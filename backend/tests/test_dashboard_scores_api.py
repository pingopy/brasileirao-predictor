from sqlalchemy import select
from test_score_api import client
from app.dashboard_predictions import create_dashboard_router


def test_dashboard_includes_today_preview_and_future_without_writing(client):
    api,engine,table=client
    match=type('Columns',(),{'id':table.c.id,'payload':table.c.payload})
    api.app.include_router(create_dashboard_router(engine,match))
    with engine.begin() as connection:
        connection.execute(table.insert(),{'id':'today','payload':{'season':2026,'round':34,'date':'2026-11-04','home':'A','away':'B','hg':None,'ag':None}})
    with engine.connect() as connection:
        before=connection.execute(select(table)).all()
    response=api.get('/predictions/dashboard?season=2026')
    assert response.status_code == 200 and response.headers['cache-control'] == 'no-store'
    rows=response.json()['results']
    assert [row['id'] for row in rows] == ['today','future']
    assert rows[0]['day_preview'] is True
    assert all(row['prediction'] for row in rows)
    with engine.connect() as connection:
        assert connection.execute(select(table)).all() == before


def test_dashboard_rejects_unsupported_season(client):
    api,engine,table=client
    match=type('Columns',(),{'id':table.c.id,'payload':table.c.payload})
    api.app.include_router(create_dashboard_router(engine,match))
    assert api.get('/predictions/dashboard?season=2021').status_code == 422

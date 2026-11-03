"""SQL real via fixture PostgreSQL existente; adaptador preserva a transacao de teste."""
from datetime import date
from sqlalchemy.dialects import postgresql
from app import v12_service as service
from test_import_v12_postgres import database, document
import json
import pytest


class Result:
    def __init__(self, cursor):
        self.names = [column.name for column in cursor.description]
        self.rows = cursor.fetchall()

    def mappings(self):
        return [dict(zip(self.names, row)) for row in self.rows]

    def scalar_one(self):
        assert len(self.rows) == 1
        return self.rows[0][0]


class TestEngine:
    __test__ = False

    def __init__(self, connection):
        self.connection = connection

    def connect(self):
        return self

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def execution_options(self, **kwargs):
        return self

    def execute(self, statement, params=None):
        sql = str(statement.compile(dialect=postgresql.dialect(paramstyle='pyformat')))
        return Result(self.connection.execute(sql, params or {}))

    def raw_connection(self):
        connection = self.connection
        class Proxy:
            driver_connection = connection
            def close(self):
                pass
        return Proxy()


def test_import_then_read_matches_and_players(database):
    engine = TestEngine(database)
    doc = document()
    assert not service.persist(engine, json.dumps(doc).encode())['skipped']
    service.check_schema(engine)
    result = service.matches(engine, doc['season'], f"{doc['season']}-12-31", include_predictions=False)
    assert result['storage'] == 'predictor_v12'
    assert len(result['matches']) == 1
    assert result['matches'][0]['hg'] == 0
    assert result['matches'][0]['home'] == 'A'
    people = service.players(engine, doc['season'])['players']
    assert len(people) == 2
    assert people[0]['id'] != people[1]['id']


def test_postponed_does_not_get_prediction_and_pagination(database):
    engine = TestEngine(database)
    doc = document()
    doc['matches'][0].update(status='postponed', home_goals=None, away_goals=None)
    service.persist(engine, json.dumps(doc).encode())
    result = service.matches(engine, doc['season'], f"{doc['season']}-01-01")
    assert result['matches'][0]['probabilities'] is None
    people = service.players(engine, doc['season'], limit=1)
    assert len(people['players']) == 1 and people['pagination']['has_more']


def test_backend_requires_explicit_valid_value(monkeypatch):
    monkeypatch.delenv('DATA_BACKEND', raising=False)
    assert not service.enabled()
    monkeypatch.setenv('DATA_BACKEND', 'v12')
    assert service.enabled()
    monkeypatch.setenv('DATA_BACKEND', 'typo')
    with pytest.raises(ValueError):
        service.enabled()

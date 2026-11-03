import pytest
from sqlalchemy import JSON, Column, MetaData, String, Table, create_engine, event
from app.read_service import read_matches
from app.model import PreparedPredictor, predict


@pytest.fixture
def database():
    engine = create_engine('sqlite://')
    metadata = MetaData()
    table = Table('matches', metadata, Column('id', String, primary_key=True), Column('payload', JSON, nullable=False))
    metadata.create_all(engine)
    match = type('MatchColumns', (), {'id': table.c.id, 'payload': table.c.payload})
    records = [{'id': f'h{i}', 'payload': {'season': 2025, 'date': '2025-01-01', 'home': 'A', 'away': 'B', 'hg': 1, 'ag': 0}} for i in range(20)]
    records += [
        {'id': 'future1', 'payload': {'season': 2026, 'date': '2026-11-04', 'home': 'A', 'away': 'B', 'hg': None, 'ag': None}},
        {'id': 'future2', 'payload': {'season': 2026, 'date': '2026-11-05', 'home': 'B', 'away': 'A', 'hg': None, 'ag': None}},
        {'id': 'same-day', 'payload': {'season': 2026, 'date': '2026-11-03', 'home': 'C', 'away': 'D', 'hg': 9, 'ag': 9}},
        {'id': 'old', 'payload': {'season': 2021, 'date': '2021-01-01', 'home': 'A', 'away': 'B', 'hg': 9, 'ag': 0}}
    ]
    with engine.begin() as connection:
        connection.execute(table.insert(), records)
    statements = []
    def observe(connection, cursor, statement, parameters, context, executemany):
        if statement.lstrip().upper().startswith('SELECT'):
            statements.append(statement)
    event.listen(engine, 'before_cursor_execute', observe)
    yield engine, match, statements
    engine.dispose()


def test_two_selects_and_single_filtered_history(database):
    engine, match, statements = database
    result = read_matches(engine, match, 2026, '2026-11-03')
    assert len(statements) == 2
    assert len(result['matches']) == 3
    assert all('WHERE' in statement.upper() for statement in statements)
    future = [m for m in result['matches'] if m['hg'] is None]
    assert len(future) == 2
    assert all(m['history_rows'] == 20 for m in future)
    assert all(m['probabilities'] is not None for m in future)


def test_listing_only_does_not_query_history(database):
    engine, match, statements = database
    result = read_matches(engine, match, 2026, '2026-11-03', include_predictions=False)
    assert len(statements) == 1
    assert all(m['probabilities'] is None for m in result['matches'])


def test_pagination_is_stable(database):
    engine, match, statements = database
    first = read_matches(engine, match, 2026, '2026-11-03', limit=1, include_predictions=False)
    second = read_matches(engine, match, 2026, '2026-11-03', limit=1, offset=1, include_predictions=False)
    assert first['pagination']['has_more']
    assert first['matches'][0]['id'] == 'same-day'
    assert second['matches'][0]['id'] == 'future1'
    assert len(statements) == 2


def test_history_not_needed_for_finished_season(database):
    engine, match, statements = database
    result = read_matches(engine, match, 2025, '2026-11-03')
    assert len(statements) == 1
    assert len(result['matches']) == 20


def test_rejects_invalid_parameters(database):
    engine, match, statements = database
    with pytest.raises(ValueError):
        read_matches(engine, match, 2021, '2026-11-03')
    with pytest.raises(ValueError):
        read_matches(engine, match, 2026, '2026-11-03', limit=501)
    assert not statements


def test_prepared_predictor_preserves_interface_and_snapshot():
    history = [{'home': 'A', 'away': 'B', 'hg': 1, 'ag': 0} for _ in range(20)]
    prepared = PreparedPredictor(history)
    expected = predict(history, 'A', 'B')
    assert prepared.predict('A', 'B') == expected
    history[0]['hg'] = 99
    assert prepared.predict('A', 'B') == expected
    assert PreparedPredictor([]).predict('A', 'B') is None

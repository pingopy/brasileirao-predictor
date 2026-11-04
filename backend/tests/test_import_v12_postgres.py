"""Exige banco PostgreSQL vazio dedicado cujo nome termine em _test. Tudo sofre rollback."""
import json
import os
import re
from pathlib import Path
import pytest
from app.import_v12 import import_document
from app.scope import get_seasons


@pytest.fixture
def database():
    url = os.environ.get('TEST_DATABASE_URL')
    if not url:
        pytest.skip('Defina TEST_DATABASE_URL para banco descartavel dedicado')
    psycopg = pytest.importorskip('psycopg')
    connection = psycopg.connect(url, autocommit=True)
    try:
        name = connection.execute('SELECT current_database()').fetchone()[0]
        if not name.endswith('_test'):
            pytest.fail('Recusado: banco deve terminar em _test')
        connection.execute('BEGIN')
        if connection.execute("SELECT to_regnamespace('predictor_v12')").fetchone()[0] is not None:
            pytest.fail('Recusado: schema predictor_v12 deve estar ausente')
        migrations = Path(__file__).resolve().parents[1] / 'migrations'
        for filename in ('001_v12_initial.sql', '002_rolling_seasons.sql'):
            sql = (migrations / filename).read_text(encoding='utf-8')
            sql = re.sub(r'(?m)^(BEGIN|COMMIT);\s*$', '', sql)
            connection.execute(sql)
        yield connection
    finally:
        if not connection.closed:
            connection.execute('ROLLBACK')
            connection.close()


def document():
    year = get_seasons()[-1]
    return {'competition': 'BRA-Serie A', 'season': year, 'source': 'synthetic-test',
            'source_url': 'https://example.org/synthetic', 'retrieved_at': f'{year}-01-01T00:00:00+00:00',
            'teams': [{'source_id': 'a', 'name': 'A'}, {'source_id': 'b', 'name': 'B'}],
            'players': [{'source_id': 'p1', 'name': 'Homonimo'}, {'source_id': 'p2', 'name': 'Homonimo'}],
            'matches': [{'source_id': 'm', 'date': f'{year}-01-01', 'home_team_id': 'a',
                         'away_team_id': 'b', 'status': 'finished', 'home_goals': 0, 'away_goals': 0}],
            'player_stats': [{'player_id': 'p1', 'team_id': 'a', 'metrics': {'summary.goals': None}},
                             {'player_id': 'p2', 'team_id': 'a', 'metrics': {'summary.goals': 0}}]}


def load(connection, doc):
    return import_document(connection, json.dumps(doc, allow_nan=False).encode())


def test_reimport_and_homonyms(database):
    doc = document()
    assert not load(database, doc)['skipped']
    assert load(database, doc)['skipped']
    assert database.execute('SELECT count(*) FROM predictor_v12.matches').fetchone()[0] == 1
    assert database.execute('SELECT count(*) FROM predictor_v12.players').fetchone()[0] == 2
    assert database.execute('SELECT count(*) FROM predictor_v12.import_batches').fetchone()[0] == 1


def test_corrected_result_and_return_to_previous_file(database):
    doc = document()
    load(database, doc)
    doc['matches'][0]['home_goals'] = 2
    assert not load(database, doc)['skipped']
    assert database.execute('SELECT home_goals FROM predictor_v12.matches').fetchone()[0] == 2
    doc['matches'][0]['home_goals'] = 0
    assert not load(database, doc)['skipped']
    assert database.execute('SELECT home_goals FROM predictor_v12.matches').fetchone()[0] == 0
    assert database.execute('SELECT count(*) FROM predictor_v12.matches').fetchone()[0] == 1


def test_metrics_merge_and_provenance(database):
    doc = document()
    load(database, doc)
    doc['player_stats'][0]['metrics'] = {'passing.completed': 7}
    load(database, doc)
    metrics, provenance = database.execute("SELECT metrics,provenance FROM predictor_v12.player_season_stats s JOIN predictor_v12.players p ON p.id=s.player_id WHERE p.source_player_id='p1'").fetchone()
    assert metrics == {'summary.goals': None, 'passing.completed': 7}
    assert provenance['summary.goals']['batch_id'] != provenance['passing.completed']['batch_id']


def test_conflicting_match_rolls_back_whole_batch(database):
    doc = document()
    load(database, doc)
    doc['matches'][0]['source_id'] = 'another-id-same-match'
    with pytest.raises(Exception) as failure:
        load(database, doc)
    assert failure.value.__class__.__name__ == 'UniqueViolation'
    assert database.execute('SELECT count(*) FROM predictor_v12.import_batches').fetchone()[0] == 1
    assert database.execute('SELECT count(*) FROM predictor_v12.matches').fetchone()[0] == 1


def test_finished_result_cannot_disappear(database):
    doc = document()
    load(database, doc)
    doc['matches'][0].update(status='scheduled', home_goals=None, away_goals=None)
    with pytest.raises(ValueError):
        load(database, doc)
    assert database.execute('SELECT status,home_goals FROM predictor_v12.matches').fetchone() == ('finished', 0)
    assert database.execute('SELECT count(*) FROM predictor_v12.import_batches').fetchone()[0] == 1


def test_season_rollover_and_history_retention(database, monkeypatch):
    year = get_seasons()[-1]
    doc = document()
    doc['season'] = year - 4
    doc['matches'][0]['date'] = f'{year - 4}-01-01'
    load(database, doc)
    monkeypatch.setattr('app.scope.current_year', lambda: year + 1)
    future = document()
    future['retrieved_at'] = f'{year + 1}-01-01T00:00:00+00:00'
    load(database, future)
    assert database.execute('SELECT season FROM predictor_v12.matches ORDER BY season').fetchall() == [(year - 4,), (year + 1,)]
    with pytest.raises(ValueError):
        load(database, doc)

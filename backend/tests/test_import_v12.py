from copy import deepcopy
import pytest
from app.import_v12 import validate_document


def document():
    return {'competition': 'BRA-Serie A', 'season': 2027, 'source': 'verified-source',
            'source_url': 'https://example.org/source', 'retrieved_at': '2027-01-01T00:00:00+00:00',
            'teams': [{'source_id': 'a', 'name': 'A'}, {'source_id': 'b', 'name': 'B'}],
            'players': [{'source_id': 'p1', 'name': 'Homonimo'}, {'source_id': 'p2', 'name': 'Homonimo'}],
            'matches': [{'source_id': 'm1', 'date': '2027-01-01', 'home_team_id': 'a',
                         'away_team_id': 'b', 'status': 'finished', 'home_goals': 0, 'away_goals': 0}],
            'player_stats': [{'player_id': 'p1', 'team_id': 'a', 'metrics': {'goals': None}}]}


def test_accepts_rollover_homonyms_and_verified_zero_score():
    doc = document()
    assert validate_document(doc, 2027) is doc
    assert doc['player_stats'][0]['metrics']['goals'] is None


@pytest.mark.parametrize('field,value', [('season', 2022), ('season', True), ('competition', 'other'),
                                         ('source_url', 'http://example.org'), ('retrieved_at', '2027-01-01')])
def test_rejects_invalid_metadata(field, value):
    doc = document()
    doc[field] = value
    with pytest.raises(ValueError):
        validate_document(doc, 2027)


@pytest.mark.parametrize('status', ['scheduled', 'postponed', 'cancelled', 'unknown'])
def test_does_not_infer_finished_from_zero_score(status):
    doc = document()
    doc['matches'][0]['status'] = status
    with pytest.raises(ValueError):
        validate_document(doc, 2027)


@pytest.mark.parametrize('value', [True, -1, 1.5, None])
def test_rejects_invalid_finished_goals(value):
    doc = document()
    doc['matches'][0]['home_goals'] = value
    with pytest.raises(ValueError):
        validate_document(doc, 2027)


@pytest.mark.parametrize('value', [True, float('nan'), float('inf'), '0'])
def test_rejects_unverified_metric_types(value):
    doc = document()
    doc['player_stats'][0]['metrics']['goals'] = value
    with pytest.raises(ValueError):
        validate_document(doc, 2027)


def test_rejects_duplicate_match():
    doc = document()
    doc['matches'].append(deepcopy(doc['matches'][0]))
    with pytest.raises(ValueError):
        validate_document(doc, 2027)


def test_rejects_missing_player_id():
    doc = document()
    doc['players'][0]['source_id'] = ''
    with pytest.raises(ValueError):
        validate_document(doc, 2027)

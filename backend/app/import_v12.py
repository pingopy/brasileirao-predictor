"""Importacao transacional de um documento normalizado; CLI valida sem escrever por padrao."""
import argparse
import hashlib
import json
import math
import os
from datetime import date, datetime
from urllib.parse import urlparse

from .scope import validate_season

RULES_VERSION = 'v12-normalized-1'


def identifier(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError('Nome ou ID estavel ausente')
    return value.strip()


def validate_document(doc, reference_year=None):
    if not isinstance(doc, dict) or doc.get('competition') != 'BRA-Serie A':
        raise ValueError('Documento ou competicao invalida')
    validate_season(doc.get('season'), reference_year)
    identifier(doc.get('source'))
    url = urlparse(identifier(doc.get('source_url')))
    if url.scheme != 'https' or not url.netloc:
        raise ValueError('source_url deve ser HTTPS')
    stamp = datetime.fromisoformat(identifier(doc.get('retrieved_at')))
    if stamp.utcoffset() is None:
        raise ValueError('retrieved_at deve incluir fuso')
    for name in ('teams', 'players', 'matches', 'player_stats'):
        if not isinstance(doc.get(name), list) or len(doc[name]) > 10000:
            raise ValueError(f'Lista invalida: {name}')
    if not doc['matches'] and not doc['player_stats']:
        raise ValueError('Documento sem jogos ou estatisticas')
    ids = {}
    for name in ('teams', 'players'):
        ids[name] = set()
        for row in doc[name]:
            key = identifier(row.get('source_id'))
            if key != row['source_id'] or key in ids[name]:
                raise ValueError('ID duplicado ou com espacos')
            identifier(row.get('name'))
            ids[name].add(key)
    match_ids, pairs = set(), set()
    for row in doc['matches']:
        key = identifier(row.get('source_id'))
        pair = (row.get('home_team_id'), row.get('away_team_id'))
        if key != row['source_id'] or key in match_ids or pair in pairs:
            raise ValueError('Partida duplicada ou ID invalido')
        if pair[0] == pair[1] or any(team not in ids['teams'] for team in pair):
            raise ValueError('Clubes da partida invalidos')
        if date.fromisoformat(row['date']).year != doc['season']:
            raise ValueError('Data fora da temporada')
        if row.get('round') is not None and (type(row['round']) is not int or row['round'] <= 0):
            raise ValueError('Rodada invalida')
        if row.get('status') not in ('scheduled', 'finished', 'postponed', 'cancelled'):
            raise ValueError('Status deve ser explicito')
        goals = (row.get('home_goals'), row.get('away_goals'))
        if row['status'] == 'finished':
            if any(type(value) is not int or value < 0 for value in goals):
                raise ValueError('Jogo encerrado exige placar verificado')
        elif goals != (None, None):
            raise ValueError('Jogo nao encerrado nao pode conter resultado')
        match_ids.add(key)
        pairs.add(pair)
    stat_keys = set()
    for row in doc['player_stats']:
        key = (row.get('player_id'), row.get('team_id'))
        if key in stat_keys or key[0] not in ids['players'] or key[1] not in ids['teams']:
            raise ValueError('Identidade ou estatistica duplicada/invalida')
        metrics = row.get('metrics')
        if not isinstance(metrics, dict) or not metrics:
            raise ValueError('Metricas ausentes')
        for name, value in metrics.items():
            identifier(name)
            if value is not None and (type(value) not in (int, float) or not math.isfinite(value)):
                raise ValueError('Metrica deve ser numero finito ou null; ausencia nao vira zero')
        stat_keys.add(key)
    return doc


def import_document(connection, raw):
    doc = validate_document(json.loads(raw))
    digest = hashlib.sha256(raw).hexdigest()
    base = (doc['competition'], doc['season'], doc['source'])
    summary = {'sha256': digest, 'rules_version': RULES_VERSION, 'skipped': False,
               'matches': len(doc['matches']), 'player_stats': len(doc['player_stats'])}
    # Um documento por transacao; lock tambem serializa a verificacao de reimportacao.
    with connection.transaction(), connection.cursor() as cur:
        cur.execute('SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))',
                    (json.dumps(base),))
        cur.execute('SELECT file_sha256, rules_version FROM predictor_v12.import_batches '
                    'WHERE competition=%s AND season=%s AND source=%s ORDER BY id DESC LIMIT 1', base)
        if cur.fetchone() == (digest, RULES_VERSION):
            return dict(summary, skipped=True)
        cur.execute('INSERT INTO predictor_v12.import_batches '
                    '(competition, season, source, source_url, file_sha256, retrieved_at, rules_version) '
                    'VALUES (%s,%s,%s,%s,%s,%s,%s) RETURNING id',
                    (*base, doc['source_url'], digest, doc['retrieved_at'], RULES_VERSION))
        batch = cur.fetchone()[0]
        entities = {}
        for name, column in (('teams', 'source_team_id'), ('players', 'source_player_id')):
            entities[name] = {}
            for row in doc[name]:
                cur.execute(f'INSERT INTO predictor_v12.{name} (source,{column},name) VALUES (%s,%s,%s) '
                            f'ON CONFLICT (source,{column}) DO UPDATE SET name=EXCLUDED.name RETURNING id',
                            (doc['source'], row['source_id'], row['name']))
                entities[name][row['source_id']] = cur.fetchone()[0]
        for row in doc['matches']:
            cur.execute('INSERT INTO predictor_v12.matches '
                        '(competition,season,source,source_match_id,match_date,round,home_team_id,away_team_id,home_goals,away_goals,status,import_batch_id) '
                        'VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s) '
                        'ON CONFLICT (source,competition,season,source_match_id) DO UPDATE SET '
                        'match_date=EXCLUDED.match_date,round=EXCLUDED.round,home_goals=EXCLUDED.home_goals,'
                        'away_goals=EXCLUDED.away_goals,status=EXCLUDED.status,import_batch_id=EXCLUDED.import_batch_id '
                        'WHERE matches.home_team_id=EXCLUDED.home_team_id AND matches.away_team_id=EXCLUDED.away_team_id '
                        "AND (matches.status <> 'finished' OR EXCLUDED.status = 'finished') RETURNING id",
                        (*base, row['source_id'], row['date'], row.get('round'),
                         entities['teams'][row['home_team_id']], entities['teams'][row['away_team_id']],
                         row.get('home_goals'), row.get('away_goals'), row['status'], batch))
            if cur.fetchone() is None:
                raise ValueError('Identidade alterada ou tentativa de remover resultado encerrado; lote revertido')
        for row in doc['player_stats']:
            provenance = {name: {'batch_id': batch, 'source_url': doc['source_url'],
                                 'retrieved_at': doc['retrieved_at'], 'rules_version': RULES_VERSION}
                          for name in row['metrics']}
            cur.execute('INSERT INTO predictor_v12.player_season_stats '
                        '(competition,season,player_id,team_id,metrics,provenance,import_batch_id) '
                        'VALUES (%s,%s,%s,%s,%s::jsonb,%s::jsonb,%s) '
                        'ON CONFLICT (competition,season,player_id,team_id) DO UPDATE SET '
                        'metrics=player_season_stats.metrics || EXCLUDED.metrics,'
                        'provenance=player_season_stats.provenance || EXCLUDED.provenance,'
                        'import_batch_id=EXCLUDED.import_batch_id',
                        (doc['competition'], doc['season'], entities['players'][row['player_id']],
                         entities['teams'][row['team_id']], json.dumps(row['metrics'], allow_nan=False),
                         json.dumps(provenance), batch))
    return summary


def main():
    from pathlib import Path
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file', type=Path)
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    raw = args.file.read_bytes()
    validate_document(json.loads(raw))
    if not args.apply:
        print(json.dumps({'mode': 'validation', 'valid': True, 'database_changed': False}))
        return
    import psycopg
    with psycopg.connect(os.environ['DATABASE_URL'].replace('postgresql+psycopg://', 'postgresql://', 1), autocommit=True) as connection:
        print(json.dumps(import_document(connection, raw)))


if __name__ == '__main__':
    main()

"""Previsao e simulacao somente leitura; datas, nao rodadas, definem o corte."""
import hashlib
import json
from datetime import date, datetime, timezone
from .model import PreparedPredictor, SCORE_MODEL_VERSION
from .scope import SEASONS, validate_season


def completed(row):
    return (type(row.get('hg')) is int and type(row.get('ag')) is int
            and row['hg'] >= 0 and row['ag'] >= 0
            and row.get('status', 'finished') == 'finished')


def generate(records, season, round_start=1, round_end=38, mode='automatic',
             as_of=None, match_id=None, today=None):
    validate_season(season)
    if (type(round_start) is not int or type(round_end) is not int
            or not 1 <= round_start <= round_end <= 38):
        raise ValueError('Intervalo deve satisfazer 1 <= rodada inicial <= final <= 38')
    if mode not in ('automatic', 'manual'):
        raise ValueError('Modo invalido')
    today = date.fromisoformat(today) if today else datetime.now(timezone.utc).date()
    reference = date.fromisoformat(as_of) if as_of else today
    if reference > today:
        raise ValueError('Data de corte nao pode estar no futuro')
    if mode == 'automatic' and (as_of is not None or match_id is not None):
        raise ValueError('Corte e partida especifica sao opcoes da simulacao manual')
    first_season = max(SEASONS[0], season - 4)
    available = [dict(row) for row in records if first_season <= row['season'] <= season]
    targets = [row for row in available if row['season'] == season
               and type(row.get('round')) is int and round_start <= row['round'] <= round_end
               and (match_id is None or str(row['id']) == match_id)]
    if match_id is not None and not targets:
        raise ValueError('Partida nao encontrada na temporada e intervalo selecionados')
    if mode == 'automatic':
        targets = [row for row in targets if date.fromisoformat(row['date']) > today
                   and row.get('hg') is None and row.get('ag') is None
                   and row.get('status', 'scheduled') == 'scheduled']
    targets.sort(key=lambda row: (row['date'], row['home'], str(row['id'])))
    historical = [row for row in available if completed(row)]
    cache, results = {}, []
    for row in targets:
        target_day = date.fromisoformat(row['date'])
        cutoff = min(reference, target_day).isoformat()
        if cutoff not in cache:
            history = [r for r in historical if r['date'] < cutoff]
            snapshot = json.dumps(sorted(history, key=lambda r: str(r['id'])), sort_keys=True, ensure_ascii=True)
            cache[cutoff] = (PreparedPredictor(history), len(history),
                             max((r['date'] for r in history), default=None),
                             hashlib.sha256(snapshot.encode()).hexdigest())
        predictor, size, maximum, digest = cache[cutoff]
        prediction = predictor.scorelines(row['home'], row['away'])
        actual = [row['hg'], row['ag']] if completed(row) and target_day < reference else None
        results.append({'id': str(row['id']), 'season': season, 'round': row['round'],
                        'date': row['date'], 'home': row['home'], 'away': row['away'],
                        'prediction': prediction, 'actual_score': actual,
                        'reason': None if prediction else 'Historico insuficiente: minimo de 20 jogos',
                        'history_rows': size, 'history_max_date': maximum, 'history_sha256': digest,
                        'cutoff_date_exclusive_utc': cutoff, 'retrospective': target_day < today})
    evaluated = [row for row in results if row['prediction'] and row['actual_score'] is not None]
    exact = top3 = error = 0
    for row in evaluated:
        options = row['prediction']['top_scores']
        actual = row['actual_score']
        best = options[0]
        exact += int([best['home_goals'], best['away_goals']] == actual)
        top3 += int(any([p['home_goals'], p['away_goals']] == actual for p in options))
        error += (abs(best['home_goals'] - actual[0]) + abs(best['away_goals'] - actual[1])) / 2
    count = len(evaluated)
    return {'mode': mode, 'season': season, 'round_start': round_start, 'round_end': round_end,
            'as_of_exclusive_utc': reference.isoformat(), 'model_version': SCORE_MODEL_VERSION,
            'experimental': True, 'results': results,
            'metrics': {'evaluated_past_games': count,
                        'exact_score_accuracy': exact / count if count else None,
                        'top3_score_accuracy': top3 / count if count else None,
                        'mean_absolute_goals_error': error / count if count else None},
            'warning': 'Probabilidades experimentais. Snapshot atual; publicacao historica nao comprovada. '
                       'Sem resultados do dia do corte ou posteriores. Automatico exclui jogos de hoje por falta de horario confiavel.'}

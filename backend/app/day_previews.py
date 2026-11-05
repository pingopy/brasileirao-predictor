"""Previas do dia separadas das previsoes futuras; nao comprovam inicio ou fim do jogo."""
from .score_predictions import generate
from .scope import validate_season


def today_previews(records, season, today):
    validate_season(season)
    targets = [row for row in records if row['season'] == season and row['date'] == today
               and row.get('hg') is None and row.get('ag') is None
               and row.get('status', 'scheduled') == 'scheduled'
               and type(row.get('round')) is int and 1 <= row['round'] <= 38]
    results = []
    for row in targets:
        report = generate(records, season, row['round'], row['round'], 'manual',
                          as_of=today, match_id=str(row['id']), today=today)
        for value in report['results']:
            value['day_preview'] = True
            results.append(value)
    return results

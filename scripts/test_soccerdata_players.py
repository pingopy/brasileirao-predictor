"""Consulta estatisticas individuais de uma unica partida."""
import argparse
import json
import platform
from datetime import datetime, timezone
from importlib.metadata import version
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--match-id', default='384fc731')
    parser.add_argument('--league', default='BRA-Serie A')
    parser.add_argument('--season', type=int, default=2025)
    args = parser.parse_args()
    run = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    output = ROOT / 'data' / 'validation' / 'soccerdata_players' / run
    output.mkdir(parents=True, exist_ok=False)
    report = {'status': 'started', 'python': platform.python_version(),
              'league': args.league, 'season': args.season,
              'requested_match_id': args.match_id, 'stat_type': 'summary'}
    try:
        import soccerdata as sd

        report['soccerdata_version'] = version('soccerdata')
        report['pandas_version'] = version('pandas')
        source = sd.FBref(leagues=args.league, seasons=args.season,
                          data_dir=ROOT / 'data' / 'cache' / 'soccerdata' / 'FBref')
        print('Consultando summary somente da partida:', args.match_id, flush=True)
        players = source.read_player_match_stats(stat_type='summary', match_id=[args.match_id])
        players.to_csv(output / 'players_summary.csv')
        report.update({
            'rows': len(players),
            'index_names': [str(n) for n in players.index.names],
            'columns': [list(c) if isinstance(c, tuple) else str(c) for c in players.columns],
            'duplicate_index_rows': int(players.index.duplicated().sum()),
            'missing_values': [{'column': list(c) if isinstance(c, tuple) else str(c),
                                'count': int(players[c].isna().sum())}
                               for c in players.columns],
        })
        if players.empty:
            raise ValueError('Nenhuma estatistica individual retornada.')
        report['status'] = 'downloaded_not_validated'
        print('Linhas recebidas:', len(players))
        print(players.head().to_string())
        return 0
    except Exception as exc:
        report.update({'status': 'failed', 'error_type': type(exc).__name__})
        print('Falha:', type(exc).__name__, str(exc))
        return 1
    finally:
        (output / 'report.json').write_text(
            json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
        print('Arquivos locais:', output)


if __name__ == '__main__':
    raise SystemExit(main())

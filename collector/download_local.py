"""Calendarios FBref locais; nao importa no banco e nao modifica o worker."""
import argparse
import hashlib
import inspect
import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--start', type=int, default=2020)
    parser.add_argument('--end', type=int, default=datetime.now().year)
    parser.add_argument('--output', type=Path, default=Path.home() / 'brasileirao-data' / 'fbref')
    parser.add_argument('--browser', type=Path)
    args = parser.parse_args()
    if not 2020 <= args.start <= args.end <= datetime.now().year:
        parser.error('Intervalo invalido: usar de 2020 ate o ano atual')
    root = args.output.expanduser().resolve()
    root.mkdir(parents=True, exist_ok=True)
    os.environ['SOCCERDATA_DIR'] = str(root)
    config = root / 'config'
    config.mkdir(exist_ok=True)
    league_file = config / 'league_dict.json'
    leagues = json.loads(league_file.read_text(encoding='utf-8')) if league_file.exists() else {}
    leagues['BRA-Serie A'] = {'FBref': 'Campeonato Brasileiro Serie A'.replace('Serie', 'S\u00e9rie'), 'season_start': 'Jan', 'season_end': 'Dec'}
    league_file.write_text(json.dumps(leagues, ensure_ascii=True, indent=2), encoding='utf-8')
    import soccerdata as sd
    from importlib.metadata import version
    signature = inspect.signature(sd.FBref)
    if 'headless' not in signature.parameters:
        parser.error('FBref instalado nao expoe headless; nao prosseguir automaticamente')
    manifest_file = root / 'downloads.json'
    manifest = json.loads(manifest_file.read_text(encoding='utf-8')) if manifest_file.exists() else {}
    for season in range(args.start, args.end + 1):
        key = str(season)
        path = root / f'schedule-{season}.csv'
        old = manifest.get(key, {})
        if path.exists() and old.get('status') == 'downloaded' and hashlib.sha256(path.read_bytes()).hexdigest() == old.get('sha256'):
            print(f'{season}: arquivo local verificado, sem nova consulta', flush=True)
            continue
        if path.exists():
            parser.error(f'Arquivo sem comprovacao valida: {path}; preservar e escolher outra pasta')
        entry = {'season': season, 'source': 'FBref via soccerdata', 'soccerdata_version': version('soccerdata'), 'started_at': datetime.now(timezone.utc).isoformat()}
        failed = False
        try:
            print(f'{season}: consultando calendario com navegador visivel', flush=True)
            options = {'leagues': 'BRA-Serie A', 'seasons': season, 'headless': False, 'no_cache': False, 'data_dir': root / 'cache'}
            if args.browser:
                options['path_to_browser'] = args.browser
            frame = sd.FBref(**options).read_schedule()
            if frame.empty:
                raise ValueError('Calendario vazio')
            required = {'date', 'home_team', 'away_team', 'score', 'week'}
            if not required.issubset(frame.columns):
                raise ValueError('Colunas esperadas ausentes')
            temporary = path.with_suffix('.tmp')
            frame.to_csv(temporary, encoding='utf-8-sig')
            temporary.replace(path)
            entry.update(status='downloaded', rows=len(frame), completed_scores=int(frame['score'].fillna('').astype(str).str.strip().ne('').sum()), sha256=hashlib.sha256(path.read_bytes()).hexdigest(), file=path.name, completeness_verified=False)
            print(f'{season}: {len(frame)} linhas salvas; completude ainda nao auditada', flush=True)
        except Exception as exc:
            entry.update(status='failed', error_type=type(exc).__name__, error=str(exc))
            failed = True
        manifest[key] = entry
        temporary_manifest = manifest_file.with_suffix('.tmp')
        temporary_manifest.write_text(json.dumps(manifest, ensure_ascii=True, indent=2), encoding='utf-8')
        temporary_manifest.replace(manifest_file)
        if failed:
            print(f'{season}: falhou; lote interrompido. Consulte downloads.json. Sem importacao no banco.', flush=True)
            return 1
        time.sleep(10)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

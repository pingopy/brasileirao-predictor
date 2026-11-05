"""Coletor isolado; falhas pausam persistentemente novos acessos a fonte."""
import fcntl
import json
import os
import signal
import subprocess
import sys
import threading
import time
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

ROOT = Path('/collector')
API = os.environ.get('API_URL', 'http://api:8000')
INTERVAL = max(3600, int(os.environ.get('SYNC_INTERVAL_SECONDS', '21600')))
STATE = ROOT / 'status.json'
PAUSE_FILE = ROOT / 'source-paused.json'


def read_state():
    try:
        return json.loads(STATE.read_text())
    except (OSError, ValueError):
        return {'status': 'waiting', 'last_success': None}


def update(**values):
    state = read_state()
    state.update(values)
    temporary = ROOT / 'status.tmp'
    temporary.write_text(json.dumps(state), encoding='utf-8')
    temporary.replace(STATE)


def source_is_paused():
    return PAUSE_FILE.exists() or read_state().get('status') in ('failed', 'blocked')


def pause_source(phase, error_type, http_status=None):
    if not PAUSE_FILE.exists():
        marker = {'paused_at': datetime.now(timezone.utc).isoformat(), 'phase': phase,
                  'error_type': error_type, 'http_status': http_status}
        temporary = PAUSE_FILE.with_suffix('.tmp')
        temporary.write_text(json.dumps(marker), encoding='utf-8')
        temporary.replace(PAUSE_FILE)
    update(status='blocked', phase='source_paused', current_season=None, failed_phase=phase,
           error_type=error_type, http_status=http_status,
           error='Coleta pausada apos falha. Revise os logs; se houver CAPTCHA, nao automatize sua resolucao nem force novas tentativas. Use CSV obtido legitimamente ou fonte autorizada. Dados anteriores preservados.')
    print('Coleta pausada persistentemente; nao sera retomada por reinicio do container.', flush=True)


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != '/status':
            self.send_error(404)
            return
        body = json.dumps(read_state()).encode()
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


def get(path):
    with urlopen(API + path, timeout=30) as response:
        return json.load(response)


def upload(path):
    boundary = 'predictor-calendar-boundary'
    body = (f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="schedule.csv"\r\nContent-Type: text/csv\r\n\r\n').encode()
    body += path.read_bytes() + f'\r\n--{boundary}--\r\n'.encode()
    request = Request(API + '/imports/schedule', data=body,
                      headers={'Content-Type': f'multipart/form-data; boundary={boundary}'})
    with urlopen(request, timeout=120) as response:
        return json.load(response)


def collect(season):
    path = ROOT / f'schedule-{season}.csv'
    temporary = path.with_suffix('.tmp')
    temporary.unlink(missing_ok=True)
    code = ("import inspect; import soccerdata as sd; from pathlib import Path; "
            "assert 'headless' in inspect.signature(sd.FBref).parameters, 'FBref sem parametro headless; revisar versao'; "
            "s=sd.FBref(leagues='BRA-Serie A',seasons=int(__import__('sys').argv[1]),headless=False,no_cache=True,data_dir=Path('/collector/cache')); "
            "d=s.read_schedule(); assert not d.empty, 'Calendario vazio'; "
            "assert {'date','home_team','away_team','score','week'}.issubset(d.columns), 'Colunas do calendario ausentes'; "
            "print('SOURCE_SUMMARY season='+__import__('sys').argv[1]+' rows='+str(len(d))+' scores='+str(int(d['score'].fillna('').astype(str).str.strip().ne('').sum())),flush=True); "
            "d.to_csv(__import__('sys').argv[2])")
    update(current_season=season, phase='fetch')
    print(f'Coleta {season}: iniciando FBref sem cache, navegador visivel no Xvfb', flush=True)
    process = subprocess.Popen([sys.executable, '-c', code, str(season), str(temporary)], start_new_session=True)
    try:
        result = process.wait(timeout=720)
        if result != 0:
            raise RuntimeError(f'FBref terminou com codigo {result}; confira o erro do processo acima')
        if not temporary.exists() or temporary.stat().st_size == 0:
            raise ValueError('Coleta nao produziu calendario valido')
        update(phase='import')
        print(f'Coleta {season}: enviando calendario para a API', flush=True)
        imported = upload(temporary)['imported']
        temporary.replace(path)
        update(phase='idle', last_season_imported=season, last_imported_rows=imported)
        print(f'Coleta {season}: API processou {imported} registros', flush=True)
        return imported
    finally:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        temporary.unlink(missing_ok=True)


def main():
    ROOT.mkdir(parents=True, exist_ok=True)
    lock = (ROOT / 'worker.lock').open('w')
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    previous = read_state()
    paused = source_is_paused()
    server = HTTPServer(('0.0.0.0', 8001), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    if paused:
        pause_source(previous.get('failed_phase', previous.get('phase', 'unknown')),
                     previous.get('error_type') or 'PreviousFailure', previous.get('http_status'))
        threading.Event().wait()
        return
    config = ROOT / 'config'
    config.mkdir(exist_ok=True)
    (config / 'league_dict.json').write_text(json.dumps({'BRA-Serie A': {'FBref': 'Campeonato Brasileiro Série A', 'season_start': 'Jan', 'season_end': 'Dec'}}), encoding='utf-8')
    update(status='waiting', phase='waiting_api', error=None, error_type=None, http_status=None)
    for attempt in range(60):
        try:
            get('/health')
            break
        except Exception:
            time.sleep(2)
    else:
        pause_source('waiting_api', 'ApiUnavailable')
        threading.Event().wait()
        return
    while True:
        try:
            update(status='running', phase='fetch', error=None, error_type=None, http_status=None,
                   started_at=datetime.now(timezone.utc).isoformat())
            counts = {}
            for season in (2026, 2025):
                if season == 2025 and get('/matches?season=2025')['matches']:
                    continue
                counts[str(season)] = collect(season)
            update(status='success', phase='idle', current_season=None, imported=counts,
                   last_success=datetime.now(timezone.utc).isoformat())
        except Exception as exc:
            phase = read_state().get('phase', 'unknown')
            code = exc.code if isinstance(exc, HTTPError) else None
            print(f'Sincronizacao falhou: phase={phase} type={type(exc).__name__} http={code}', flush=True)
            if isinstance(exc, RuntimeError):
                print(str(exc), flush=True)
            pause_source(phase, type(exc).__name__, code)
            threading.Event().wait()
            return
        time.sleep(INTERVAL)


if __name__ == '__main__':
    main()

"""Coletor de calendario isolado da API; sem coleta individual nesta etapa."""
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
from urllib.request import Request, urlopen

ROOT = Path('/collector')
API = os.environ.get('API_URL', 'http://api:8000')
INTERVAL = max(3600, int(os.environ.get('SYNC_INTERVAL_SECONDS', '21600')))
STATE = ROOT / 'status.json'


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
    code = "import soccerdata as sd; from pathlib import Path; s=sd.FBref(leagues='BRA-Serie A',seasons=int(__import__('sys').argv[1]),no_cache=True,data_dir=Path('/collector/cache')); d=s.read_schedule(); assert not d.empty, 'Calendario vazio'; d.to_csv(__import__('sys').argv[2])"
    process = subprocess.Popen([sys.executable, '-c', code, str(season), str(temporary)], start_new_session=True)
    try:
        result = process.wait(timeout=720)
        if result != 0:
            raise RuntimeError('Consulta soccerdata falhou; veja logs locais do collector')
        imported = upload(temporary)['imported']
        temporary.replace(path)
        return imported
    finally:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        temporary.unlink(missing_ok=True)


def sync_cycle():
    scope = get('/scope')
    seasons = scope['seasons']
    if (not isinstance(seasons, list) or len(seasons) != 5
            or any(type(year) is not int for year in seasons)
            or seasons != list(range(seasons[0], seasons[0] + 5))
            or seasons[-1] != scope['current_season']):
        raise ValueError('Escopo da API invalido')
    counts = {}
    # Sem comprovacao de fechamento, nao congelar historico por mera presenca no banco.
    for season in reversed(seasons):
        update(current_season=season)
        counts[str(season)] = collect(season)
    return counts


def main():
    ROOT.mkdir(parents=True, exist_ok=True)
    lock = (ROOT / 'worker.lock').open('w')
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    config = ROOT / 'config'
    config.mkdir(exist_ok=True)
    (config / 'league_dict.json').write_text(json.dumps({'BRA-Serie A': {'FBref': 'Campeonato Brasileiro Série A', 'season_start': 'Jan', 'season_end': 'Dec'}}), encoding='utf-8')
    update(status='waiting', error=None)
    server = HTTPServer(('0.0.0.0', 8001), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    for attempt in range(60):
        try:
            get('/health')
            break
        except Exception:
            time.sleep(2)
    else:
        update(status='failed', error='API indisponivel; reinicie collector apos verificar API')
        server.serve_forever()
        return
    while True:
        try:
            update(status='running', error=None, started_at=datetime.now(timezone.utc).isoformat())
            counts = sync_cycle()
            update(status='success', current_season=None, imported=counts,
                   last_success=datetime.now(timezone.utc).isoformat())
        except Exception as exc:
            print('Sincronizacao falhou:', type(exc).__name__, flush=True)
            update(status='failed', current_season=None, error='Coleta ou importacao falhou. Consulte docker compose logs collector; dados existentes preservados.')
        time.sleep(INTERVAL)


if __name__ == '__main__':
    main()

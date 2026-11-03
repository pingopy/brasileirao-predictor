from math import ceil
from statistics import median


def summarize(samples):
    if not samples:
        raise ValueError('Amostras ausentes')
    times = sorted(sample['service_ms'] for sample in samples)
    return {'samples': len(samples), 'first_ms': samples[0]['service_ms'],
            'median_ms': median(times), 'p95_nearest_rank_ms': times[ceil(0.95 * len(times)) - 1],
            'select_counts': [sample['select_count'] for sample in samples],
            'query_count_ok': all(sample['select_count'] == sample['expected_selects'] for sample in samples)}


def main():
    import argparse
    import json
    import os
    from datetime import datetime, timezone
    from pathlib import Path
    from time import perf_counter
    from sqlalchemy import create_engine, event
    from .main import Match
    from .model import MODEL_VERSION
    from .read_service import read_matches
    from .scope import validate_season

    parser = argparse.ArgumentParser(description='Perfil sequencial PostgreSQL somente leitura; sem migrations.')
    parser.add_argument('--seasons', nargs='+', type=int, default=[2026])
    parser.add_argument('--runs', type=int, default=5)
    parser.add_argument('--limit', type=int, default=500)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if not 3 <= args.runs <= 10 or not 1 <= args.limit <= 500:
        parser.error('runs deve estar entre 3 e 10; limit entre 1 e 500')
    try:
        seasons = sorted({validate_season(year) for year in args.seasons})
    except ValueError as exc:
        parser.error(str(exc))
    if not args.output.parent.exists():
        parser.error('Pasta de destino inexistente')
    engine = create_engine(os.environ['DATABASE_URL'], pool_pre_ping=True,
                           isolation_level='REPEATABLE READ',
                           execution_options={'postgresql_readonly': True})
    if engine.dialect.name != 'postgresql':
        parser.error('Esta ferramenta exige PostgreSQL')
    capture = {'enabled': False, 'statements': [], 'execute_ms': 0.0}

    def begin(connection):
        connection.exec_driver_sql("SET LOCAL statement_timeout = '10s'")

    def before(connection, cursor, statement, parameters, context, executemany):
        if capture['enabled'] and statement.lstrip().upper().startswith('SELECT'):
            context._profile_started = perf_counter()
            capture['statements'].append((statement, parameters))

    def after(connection, cursor, statement, parameters, context, executemany):
        started = getattr(context, '_profile_started', None)
        if capture['enabled'] and started is not None:
            capture['execute_ms'] += (perf_counter() - started) * 1000

    event.listen(engine, 'begin', begin)
    event.listen(engine, 'before_cursor_execute', before)
    event.listen(engine, 'after_cursor_execute', after)
    report = {'generated_at': datetime.now(timezone.utc).isoformat(), 'model_version': MODEL_VERSION,
              'scope': 'Service calls in the API container; excludes HTTP and frontend; sequential warmed-pool exploratory samples, not a load test.',
              'status': 'measured_not_performance_approved', 'warnings': [], 'cases': []}
    today = datetime.now(timezone.utc).date().isoformat()
    try:
        with engine.connect() as connection:
            readonly = connection.exec_driver_sql('SHOW transaction_read_only').scalar_one()
            if readonly != 'on':
                raise RuntimeError('Transacao nao esta em modo somente leitura; interrompendo')
            report['transaction_read_only'] = readonly
            report['server_version'] = connection.exec_driver_sql('SHOW server_version').scalar_one()
            report['isolation'] = connection.exec_driver_sql('SHOW transaction_isolation').scalar_one()
        for season in seasons:
            for include in (False, True):
                samples = []
                captured_sql = []
                last_result = None
                for run in range(args.runs):
                    capture.update(enabled=True, statements=[], execute_ms=0.0)
                    started = perf_counter()
                    try:
                        result = read_matches(engine, Match, season, today, args.limit, 0, include)
                    finally:
                        capture['enabled'] = False
                    service_ms = (perf_counter() - started) * 1000
                    started = perf_counter()
                    body = json.dumps(result, ensure_ascii=True, allow_nan=False).encode('utf-8')
                    serialization_ms = (perf_counter() - started) * 1000
                    candidates = sum(m['hg'] is None and m['date'] >= today for m in result['matches'])
                    samples.append({'service_ms': service_ms, 'json_serialization_ms': serialization_ms,
                                    'sql_execute_ms_excludes_fetch': capture['execute_ms'],
                                    'select_count': len(capture['statements']),
                                    'expected_selects': 2 if include and candidates else 1,
                                    'returned_rows': len(result['matches']), 'json_bytes': len(body),
                                    'prediction_candidates': candidates,
                                    'probabilities_returned': sum(m['probabilities'] is not None for m in result['matches'])})
                    if not captured_sql:
                        captured_sql = list(capture['statements'])
                    last_result = result
                plans = []
                for statement, parameters in captured_sql:
                    if not statement.lstrip().upper().startswith('SELECT'):
                        raise RuntimeError('Somente SELECT pode ser explicado')
                    with engine.connect() as connection:
                        plan = connection.exec_driver_sql(
                            'EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) ' + statement, parameters).scalar_one()
                    plans.append({'sql': statement, 'parameters': parameters, 'plan': plan})
                case = {'season': season, 'include_predictions': include,
                        'summary': summarize(samples), 'samples': samples, 'plans': plans,
                        'has_more': last_result['pagination']['has_more']}
                report['cases'].append(case)
                if not samples[-1]['returned_rows']:
                    report['warnings'].append(f'{season}: sem partidas na pagina; desempenho desse ano nao validado')
                if include and not samples[-1]['prediction_candidates']:
                    report['warnings'].append(f'{season}: caminho de calculo nao exercitado nesta pagina/data')
                elif include and not samples[-1]['probabilities_returned']:
                    report['warnings'].append(f'{season}: candidatos sem probabilidades; verificar historico minimo')
                if case['has_more']:
                    report['warnings'].append(f'{season}: apenas a primeira pagina foi medida')
        ok = all(case['summary']['query_count_ok'] for case in report['cases'])
        report['query_count_contract_passed'] = ok
        args.output.write_text(json.dumps(report, ensure_ascii=True, indent=2, default=str), encoding='utf-8')
        print(json.dumps({'status': report['status'], 'query_count_contract_passed': ok,
                          'cases': len(report['cases']), 'warnings': report['warnings'],
                          'output': str(args.output)}, ensure_ascii=True))
        return 0 if ok else 1
    finally:
        engine.dispose()


if __name__ == '__main__':
    raise SystemExit(main())

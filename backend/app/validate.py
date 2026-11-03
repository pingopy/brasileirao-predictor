import hashlib
import json
from collections import Counter
from math import isclose, isfinite, log
from .backtest import LABELS, evaluate


def audit(records, report):
    errors = []
    warnings = []
    season, cutoff = report['season'], report['as_of_exclusive']
    used = [m for m in records if m['season'] <= season and m['date'] < cutoff
            and m['hg'] is not None and m['ag'] is not None]
    targets = [m for m in used if m['season'] == season]
    expected = [m for m in targets if sum(h['date'] < m['date'] for h in used) >= 20]
    rows = report['predictions']
    ids = [r['match_id'] for r in rows]
    if len(ids) != len(set(ids)):
        errors.append('duplicate_prediction_ids')
    if set(ids) != {m['id'] for m in expected}:
        errors.append('evaluated_coverage_mismatch')
    if (report['eligible_targets'] != len(targets) or report['evaluated'] != len(rows)
            or report['skipped'] != len(targets) - len(rows)):
        errors.append('summary_counts_mismatch')
    actual_by_id = {m['id']: m for m in targets}
    for row in rows:
        match = actual_by_id.get(row['match_id'])
        if match is None:
            errors.append('unknown_target')
            continue
        history = [h for h in used if h['date'] < match['date']]
        if not history or row['history_rows'] != len(history) or row['history_max_date'] != max(h['date'] for h in history):
            errors.append('history_mismatch:' + row['match_id'])
        truth = 'home' if match['hg'] > match['ag'] else 'draw' if match['hg'] == match['ag'] else 'away'
        if (row['actual'] != truth or row['score'] != [match['hg'], match['ag']]
                or any(row[k] != match[k] for k in ('date', 'home', 'away'))):
            errors.append('target_mismatch:' + row['match_id'])
        counts = Counter('home' if h['hg'] > h['ag'] else 'draw' if h['hg'] == h['ag'] else 'away' for h in history)
        for field in ('model', 'reference'):
            p = row[field]
            if set(p) != set(LABELS) or not all(isfinite(v) and 0 <= v <= 1 for v in p.values()) or not isclose(sum(p.values()), 1, abs_tol=1e-10):
                errors.append('invalid_probabilities:' + row['match_id'] + ':' + field)
        if any(not isclose(row['reference'][k], (counts[k] + 1) / (len(history) + 3), abs_tol=1e-12) for k in LABELS):
            errors.append('reference_mismatch:' + row['match_id'])
    for field in ('model', 'reference'):
        if not rows:
            continue
        values = {'log_loss': sum(-log(max(r[field][r['actual']], 1e-15)) for r in rows) / len(rows),
                  'brier_multiclass_sum': sum(sum((r[field][k] - int(k == r['actual'])) ** 2 for k in LABELS) for r in rows) / len(rows),
                  'accuracy': sum(max(LABELS, key=lambda k: r[field][k]) == r['actual'] for r in rows) / len(rows)}
        if any(not isclose(report[field + '_metrics'][k], v, abs_tol=1e-12) for k, v in values.items()):
            errors.append('aggregate_metrics_mismatch:' + field)
    names = sorted({m[k] for m in used for k in ('home', 'away')})
    suspicious = [n for n in names if any(ord(c) in (65533, 9500, 195, 194) for c in n)]
    previous = sum(m['season'] < season for m in used)
    if suspicious:
        warnings.append('suspected_encoding_in_database_names: inspect; no automatic repair')
    if not previous:
        warnings.append('no_prior_season_history')
    if not rows:
        warnings.append('no_evaluated_matches')
    snapshot = json.dumps(sorted(used, key=lambda m: m['id']), ensure_ascii=False, sort_keys=True, separators=(',', ':'))
    return {'status': 'failed' if errors else 'passed_with_warnings' if warnings else 'passed',
            'errors': sorted(set(errors)), 'warnings': warnings,
            'completed_history_by_season': dict(sorted(Counter(str(m['season']) for m in used).items())),
            'prior_season_rows': previous, 'database_team_names': names, 'suspicious_database_names': suspicious,
            'dataset_sha256': hashlib.sha256(snapshot.encode('utf-8')).hexdigest(),
            'scope': 'Snapshot consistency and retrospective evaluation; not prospective performance proof.'}


def main():
    import argparse
    from datetime import date, datetime, timezone
    from pathlib import Path
    from sqlalchemy import select
    from sqlalchemy.orm import Session
    from .main import Match, engine

    parser = argparse.ArgumentParser(description='Read-only database validation; UTF-8 file output.')
    parser.add_argument('--season', type=int, default=2026)
    parser.add_argument('--as-of', required=True)
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    try:
        cutoff = date.fromisoformat(args.as_of)
    except ValueError:
        parser.error('--as-of must be YYYY-MM-DD')
    if cutoff > datetime.now(timezone.utc).date():
        parser.error('--as-of cannot be in the future')
    with Session(engine) as session:
        records = [dict(m.payload, id=m.id) for m in session.scalars(select(Match))]
    report = evaluate(records, args.season, args.as_of)
    result = {'generated_at': datetime.now(timezone.utc).isoformat(),
              'audit': audit(records, report), 'backtest': report}
    Path(args.output).write_text(json.dumps(result, ensure_ascii=True, indent=2, allow_nan=False), encoding='utf-8')
    print(json.dumps({'status': result['audit']['status'], 'output': args.output}, ensure_ascii=True))
    raise SystemExit(1 if result['audit']['errors'] else 0)


if __name__ == '__main__':
    main()

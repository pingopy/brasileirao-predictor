from math import log
from .model import predict, MODEL_VERSION

LABELS = ('home', 'draw', 'away')


def outcome(match):
    return 'home' if match['hg'] > match['ag'] else 'draw' if match['hg'] == match['ag'] else 'away'


def reference(history):
    counts = {label: 1 for label in LABELS}
    for match in history:
        counts[outcome(match)] += 1
    return {label: counts[label] / (len(history) + 3) for label in LABELS}


def metrics(rows, field):
    if not rows:
        return None
    brier = loss = hits = 0
    bins = {label: [[] for _ in range(10)] for label in LABELS}
    for row in rows:
        probabilities = row[field]
        actual = row['actual']
        loss -= log(max(probabilities[actual], 1e-15))
        brier += sum((probabilities[label] - int(label == actual)) ** 2 for label in LABELS)
        hits += int(max(LABELS, key=lambda label: probabilities[label]) == actual)
        for label in LABELS:
            index = min(9, int(probabilities[label] * 10))
            bins[label][index].append((probabilities[label], int(label == actual)))
    calibration = []
    for label, groups in bins.items():
        for index, group in enumerate(groups):
            if group:
                calibration.append({'class': label, 'lower': index / 10, 'count': len(group),
                                    'mean_probability': sum(p for p, _ in group) / len(group),
                                    'observed_frequency': sum(y for _, y in group) / len(group)})
    return {'log_loss': loss / len(rows), 'brier_multiclass_sum': brier / len(rows),
            'accuracy': hits / len(rows), 'calibration': calibration}


def evaluate(records, season, as_of, predictor=predict):
    from datetime import date
    date.fromisoformat(as_of)
    eligible = [m for m in records if m['hg'] is not None and m['ag'] is not None
                and m['date'] < as_of and m['season'] <= season]
    targets = sorted((m for m in eligible if m['season'] == season),
                     key=lambda m: (m['date'], m['home'], m['away']))
    rows = []
    skipped = 0
    for match in targets:
        history = [m for m in eligible if m['date'] < match['date']]
        if len(history) < 20:
            skipped += 1
            continue
        probabilities = predictor(history, match['home'], match['away'])
        if probabilities is None:
            skipped += 1
            continue
        rows.append({'match_id': match.get('id'), 'date': match['date'],
                     'home': match['home'], 'away': match['away'],
                     'score': [match['hg'], match['ag']], 'actual': outcome(match),
                     'history_rows': len(history), 'history_max_date': max(m['date'] for m in history),
                     'model': probabilities, 'reference': reference(history)})
    return {'season': season, 'as_of_exclusive': as_of, 'model_version': MODEL_VERSION,
            'eligible_targets': len(targets), 'evaluated': len(rows), 'skipped': skipped,
            'model_metrics': metrics(rows, 'model'), 'reference_metrics': metrics(rows, 'reference'),
            'always_home_accuracy': sum(r['actual'] == 'home' for r in rows) / len(rows) if rows else None,
            'brier_convention': 'mean of sum across three classes; range 0 to 2',
            'tie_break_order': list(LABELS), 'predictions': rows}


def main():
    import argparse
    import hashlib
    import json
    import platform
    from datetime import date, datetime, timezone
    from .main import engine, Match
    from sqlalchemy import select
    from sqlalchemy.orm import Session

    parser = argparse.ArgumentParser(description='Backtest retrospectivo; somente leitura do banco.')
    parser.add_argument('--season', type=int, default=2026)
    parser.add_argument('--as-of', default=datetime.now(timezone.utc).date().isoformat())
    args = parser.parse_args()
    try:
        cutoff = date.fromisoformat(args.as_of)
    except ValueError:
        parser.error('--as-of deve usar AAAA-MM-DD')
    if cutoff > datetime.now(timezone.utc).date():
        parser.error('--as-of nao pode estar no futuro')
    with Session(engine) as session:
        records = [dict(m.payload, id=m.id) for m in session.scalars(select(Match))]
    report = evaluate(records, args.season, args.as_of)
    used = sorted((m for m in records if m['hg'] is not None and m['ag'] is not None
                   and m['date'] < args.as_of and m['season'] <= args.season), key=lambda m: m['id'])
    snapshot = json.dumps(used, ensure_ascii=False, sort_keys=True, separators=(',', ':'))
    report.update({'dataset_sha256': hashlib.sha256(snapshot.encode()).hexdigest(),
                   'python': platform.python_version(), 'generated_at': datetime.now(timezone.utc).isoformat(),
                   'warning': 'Retrospective current snapshot; historical publication times unavailable. Not a prospective validation.'})
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()

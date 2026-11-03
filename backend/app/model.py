"""Baseline Poisson independente, experimental e sem calibracao."""
from math import exp, factorial

MODEL_VERSION = 'poisson-smoothed-v0.1'


def predict(history, home, away):
    if len(history) < 20:
        return None
    base_home = sum(m['hg'] for m in history) / len(history)
    base_away = sum(m['ag'] for m in history) / len(history)

    def rate(team, scored, prior):
        values = []
        for match in history:
            if team == match['home']:
                values.append(match['hg'] if scored else match['ag'])
            elif team == match['away']:
                values.append(match['ag'] if scored else match['hg'])
        return (sum(values) + 5 * prior) / (len(values) + 5)

    mean = max((base_home + base_away) / 2, 0.1)
    lh = min(5, max(0.1, base_home * rate(home, True, mean) * rate(away, False, mean) / mean**2))
    la = min(5, max(0.1, base_away * rate(away, True, mean) * rate(home, False, mean) / mean**2))
    probabilities = [0.0, 0.0, 0.0]
    for h in range(21):
        ph = exp(-lh) * lh**h / factorial(h)
        for a in range(21):
            p = ph * exp(-la) * la**a / factorial(a)
            probabilities[0 if h > a else 1 if h == a else 2] += p
    total = sum(probabilities)
    return dict(zip(('home', 'draw', 'away'), [p / total for p in probabilities]))

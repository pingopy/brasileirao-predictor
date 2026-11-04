"""Baseline Poisson independente; previsoes experimentais, nao calibradas."""
from math import exp, factorial

MODEL_VERSION = 'poisson-smoothed-v0.1'
SCORE_MODEL_VERSION = 'poisson-scorelines-v0.1'


class PreparedPredictor:
    def __init__(self, history):
        self.size = len(history)
        self.teams = {}
        self.base_home = sum(m['hg'] for m in history) / self.size if self.size else 0
        self.base_away = sum(m['ag'] for m in history) / self.size if self.size else 0
        for match in history:
            home = self.teams.setdefault(match['home'], [0, 0, 0])
            home[0] += match['hg']
            home[1] += match['ag']
            home[2] += 1
            if match['away'] != match['home']:
                away = self.teams.setdefault(match['away'], [0, 0, 0])
                away[0] += match['ag']
                away[1] += match['hg']
                away[2] += 1

    def expected_goals(self, home, away):
        if self.size < 20:
            return None
        mean = max((self.base_home + self.base_away) / 2, 0.1)

        def rate(team, scored):
            values = self.teams.get(team, (0, 0, 0))
            return (values[0 if scored else 1] + 5 * mean) / (values[2] + 5)

        lh = min(5, max(0.1, self.base_home * rate(home, True) * rate(away, False) / mean**2))
        la = min(5, max(0.1, self.base_away * rate(away, True) * rate(home, False) / mean**2))
        return lh, la

    def predict(self, home, away):
        rates = self.expected_goals(home, away)
        if rates is None:
            return None
        lh, la = rates
        probabilities = [0.0, 0.0, 0.0]
        away_exp = exp(-la)
        for h in range(21):
            ph = exp(-lh) * lh**h / factorial(h)
            for a in range(21):
                p = ph * away_exp * la**a / factorial(a)
                probabilities[0 if h > a else 1 if h == a else 2] += p
        total = sum(probabilities)
        return dict(zip(('home', 'draw', 'away'), [p / total for p in probabilities]))

    def scorelines(self, home, away):
        rates = self.expected_goals(home, away)
        if rates is None:
            return None
        lh, la = rates
        grid = [(h, a, exp(-lh) * lh**h / factorial(h) * exp(-la) * la**a / factorial(a))
                for h in range(21) for a in range(21)]
        covered = sum(p for _, _, p in grid)
        best = sorted(grid, key=lambda row: (-row[2], row[0], row[1]))[:3]
        return {'expected_goals': {'home': lh, 'away': la},
                'top_scores': [{'home_goals': h, 'away_goals': a, 'probability': p} for h, a, p in best],
                'grid_max_goals': 20, 'covered_probability': covered,
                'tail_probability': max(0.0, 1.0 - covered)}


def predict(history, home, away):
    return PreparedPredictor(history).predict(home, away)

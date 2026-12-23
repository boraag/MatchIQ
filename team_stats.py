
# SAMPLE MATCH DATA
# Each tuple represents (goals scored, goals conceded).
# Matches are ordered from oldest to newest.

team_data = {
    "Beşiktaş": [(2, 1), (3, 0), (1, 1), (0, 2), (2, 1)],
    "Fenerbahçe": [(3, 1), (2, 0), (2, 2), (1, 0), (3, 1)],
    "Galatasaray": [(3, 0), (2, 1), (4, 1), (1, 1), (2, 0)],
    "Trabzonspor": [(1, 0), (2, 2), (0, 1), (3, 1), (1, 1)],
    "Başakşehir": [(1, 1), (2, 0), (0, 2), (1, 0), (2, 1)],

    "Arsenal": [(2, 0), (3, 1), (1, 1), (2, 1), (1, 0)],
    "Chelsea": [(2, 1), (1, 1), (0, 2), (3, 0), (2, 1)],
    "Liverpool": [(3, 0), (2, 1), (2, 2), (4, 1), (1, 0)],
    "Manchester City": [(3, 1), (2, 0), (4, 1), (1, 1), (2, 0)],
    "Manchester United": [(1, 2), (2, 0), (1, 1), (3, 1), (0, 1)],

    "Real Madrid": [(3, 0), (2, 1), (1, 1), (4, 0), (2, 1)],
    "Barcelona": [(4, 1), (3, 0), (2, 1), (2, 2), (3, 1)],
    "Atletico Madrid": [(1, 0), (2, 0), (1, 1), (0, 1), (2, 1)],
    "Sevilla": [(1, 1), (0, 2), (2, 1), (1, 0), (1, 2)],

    "Inter": [(2, 0), (3, 1), (1, 1), (2, 0), (1, 0)],
    "AC Milan": [(2, 1), (1, 1), (3, 0), (0, 1), (2, 1)],
    "Juventus": [(1, 0), (2, 0), (1, 1), (2, 1), (0, 0)],
    "Napoli": [(3, 1), (2, 0), (1, 2), (2, 1), (1, 0)],
    "Roma": [(2, 1), (1, 0), (1, 1), (0, 2), (2, 0)],

    "Bayern Munich": [(4, 0), (3, 1), (2, 2), (5, 1), (2, 0)],
    "Borussia Dortmund": [(3, 1), (2, 2), (1, 0), (0, 2), (3, 0)],
    "Bayer Leverkusen": [(2, 0), (3, 1), (2, 1), (1, 1), (4, 0)],
    "RB Leipzig": [(2, 1), (1, 0), (2, 2), (0, 1), (3, 1)],

    "Paris Saint-Germain": [(4, 0), (3, 1), (2, 0), (1, 1), (3, 0)],
    "Marseille": [(2, 1), (1, 1), (3, 0), (0, 1), (2, 0)],
    "Lyon": [(1, 0), (2, 2), (0, 2), (3, 1), (2, 1)],
    "Monaco": [(3, 1), (2, 0), (1, 1), (1, 2), (2, 0)]
}




def calculate_statistics(team_name, matches=None):

    if matches is None:
        matches = team_data[team_name]

    if not matches:
        raise ValueError("No matches available.")

    wins = 0
    draws = 0
    losses = 0

    goals_scored = 0
    goals_conceded = 0

    form = []

    for scored, conceded in matches:

        goals_scored += scored
        goals_conceded += conceded

        if scored > conceded:
            wins += 1
            form.append("W")

        elif scored == conceded:
            draws += 1
            form.append("D")

        else:
            losses += 1
            form.append("L")

    matches_played = len(matches)

    return {
        "matches_played": matches_played,
        "wins": wins,
        "draws": draws,
        "losses": losses,
        "goals_scored": goals_scored,
        "goals_conceded": goals_conceded,
        "avg_scored": goals_scored / matches_played,
        "avg_conceded": goals_conceded / matches_played,
        "win_rate": (wins / matches_played) * 100,
        "form": form
    }

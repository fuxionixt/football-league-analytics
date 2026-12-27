"""Add a made-up 10-week season to the raw tables.

Run clean_data.py once before this script, then again after it.
It is safe to run more than once: it removes its own old rows first.
"""
import os
import random
from datetime import date, timedelta
from getpass import getpass

import pandas as pd
from sqlalchemy import URL, create_engine, text

# Set FOOTBALL_DB_PASSWORD, or type the password when asked
password = os.environ.get("FOOTBALL_DB_PASSWORD") or getpass("Password for football_user: ")

engine = create_engine(URL.create(
    "mysql+pymysql",
    username="football_user",
    password=password,
    host="localhost",
    database="football_db",
))

# The same seed gives the same season every time
random.seed(2025)

WEEKS = 10
FIRST_SUNDAY = date(2025, 10, 5)
POSITIONS = ["QB", "RB", "WR"]

FIRST_NAMES = [
    "Malik", "Tobias", "Emeka", "Silas", "Devin", "Omar", "Mateo", "Isaac",
    "Rashad", "Felix", "Bruno", "Darnell", "Elias", "Jamal", "Keon", "Marcel",
    "Preston", "Ruben", "Soren", "Trevon", "Viktor", "Wendell", "Yusuf", "Cyrus",
]
LAST_NAMES = [
    "Castellane", "Drummore", "Eastwick", "Fairbourne", "Ingersoll", "Marchetti",
    "Norwell", "Quillen", "Stanwick", "Underhill", "Vasquero", "Wexford",
    "Yarborough", "Ashcroft", "Birchwood", "Dunmore", "Ellsworth", "Garrick",
    "Kingsolver", "Larkspur", "Merriweather", "Thackeray", "Rookwell", "Oakhurst",
]


def chance(probability):
    return random.random() < probability


# ---------- Functions that make the data messy ----------
def messy_date(day):
    styles = [day.isoformat(), day.strftime("%m/%d/%Y"), day.strftime("%b %d, %Y")]
    return random.choices(styles, weights=[70, 18, 12])[0]


def messy_name(first, last):
    name = f"{first} {last}"
    styles = [name, name.upper(), name.lower(), f"{last}, {first}", f" {name}"]
    return random.choices(styles, weights=[75, 6, 6, 8, 5])[0]


def messy_position(position):
    long_names = {"QB": "Quarterback", "RB": "Running Back", "WR": "wr"}
    return long_names[position] if chance(0.15) else position


def messy_height(inches):
    if chance(0.1):
        return f"{inches * 2.54:.0f} cm"
    return f"{inches // 12}-{inches % 12}"


def messy_weight(pounds):
    styles = [str(pounds), f"{pounds} lbs", "N/A"]
    return random.choices(styles, weights=[75, 20, 5])[0]


def messy_attendance(people):
    styles = [str(people), f"{people:,}", "N/A"]
    return random.choices(styles, weights=[65, 28, 7])[0]


def messy_yards(yards):
    return f"{yards} yds" if chance(0.03) else str(yards)


# ---------- Players: give every team a QB, an RB and a WR ----------
teams = pd.read_sql("SELECT * FROM teams ORDER BY team_id", engine)
players = pd.read_sql("SELECT * FROM players WHERE player_id < 2000 ORDER BY player_id", engine)

if teams.empty:
    raise SystemExit("The teams table is empty. Run clean_data.py first.")

roster = {}
for player in players.itertuples():
    if player.position in POSITIONS and pd.notna(player.team_id):
        roster.setdefault((int(player.team_id), player.position), player.player_id)

all_names = [(first, last) for first in FIRST_NAMES for last in LAST_NAMES]
all_names = [name for name in all_names if " ".join(name) not in set(players["full_name"])]
random.shuffle(all_names)

typical_size = {"QB": (75, 220), "RB": (71, 212), "WR": (73, 198)}
new_players = []
next_player_id = 2001

for team_id in teams["team_id"]:
    for position in POSITIONS:
        if (team_id, position) in roster:
            continue
        first, last = all_names.pop()
        height, weight = typical_size[position]
        new_players.append({
            "player_id": str(next_player_id),
            "full_name": messy_name(first, last),
            "team_id": str(team_id),
            "position": messy_position(position),
            "height": messy_height(height + random.randint(-2, 2)),
            "weight": messy_weight(weight + random.randint(-14, 14)),
        })
        roster[(team_id, position)] = next_player_id
        next_player_id += 1


# ---------- Schedule: every team plays once a week ----------
def make_schedule(team_ids):
    order = list(team_ids)
    random.shuffle(order)
    if len(order) % 2:
        order.append(None)
    for week in range(WEEKS):
        half = len(order) // 2
        pairs = list(zip(order[:half], reversed(order[half:])))
        for number, (home, away) in enumerate(pairs):
            if home is None or away is None:
                continue
            yield (week, away, home) if (week + number) % 2 else (week, home, away)
        order = [order[0], order[-1]] + order[1:-1]


# ---------- Play the games ----------
strength = {team_id: random.gauss(0, 0.6) for team_id in teams["team_id"]}
capacity = dict(zip(teams["team_id"], teams["stadium_capacity"].fillna(45000)))


def play(team_id, opponent_id, at_home):
    """Return a team's score and the stat lines of its three players."""
    average = 2.7 + strength[team_id] - strength[opponent_id] + (0.3 if at_home else 0)
    touchdowns = max(0, round(random.gauss(average, 1.2)))
    field_goals = random.choices([0, 1, 2, 3], weights=[25, 40, 25, 10])[0]

    # Decide who scored each touchdown. Some go to players we do not track.
    scored = random.choices(["QB", "RB", "WR", "other"], weights=[8, 37, 33, 22], k=touchdowns)

    receiving = max(8, round(random.gauss(65, 25)) + 12 * scored.count("WR"))
    rb_receiving = max(0, round(random.gauss(18, 12)))
    passing = receiving + rb_receiving + max(40, round(random.gauss(125, 40)))
    rushing = max(5, round(random.gauss(68, 26)) + 9 * scored.count("RB"))

    lines = [
        ("QB", passing, round(random.gauss(11, 10)), 0),
        ("RB", 0, rushing, rb_receiving),
        ("WR", 0, 0, receiving),
    ]
    stat_lines = [
        {
            "player_id": str(roster[(team_id, position)]),
            "passing_yards": messy_yards(passing_yards),
            "rushing_yards": messy_yards(rushing_yards),
            "receiving_yards": messy_yards(receiving_yards),
            "touchdowns": str(scored.count(position)),
        }
        for position, passing_yards, rushing_yards, receiving_yards in lines
    ]
    return 7 * touchdowns + 3 * field_goals, stat_lines


new_games = []
new_stats = []

for number, (week, home, away) in enumerate(make_schedule(teams["team_id"])):
    game_id = str(2001 + number)
    home_score, home_lines = play(home, away, at_home=True)
    away_score, away_lines = play(away, home, at_home=False)
    if home_score == away_score:
        home_score += 3  # a field goal in overtime

    people = int(capacity[home] * random.uniform(0.65, 1))
    new_games.append({
        "game_id": game_id,
        "game_date": messy_date(FIRST_SUNDAY + timedelta(weeks=week)),
        "home_team_id": str(home),
        "away_team_id": str(away),
        "home_score": "" if chance(0.01) else str(home_score),
        "away_score": "" if chance(0.01) else str(away_score),
        "attendance": messy_attendance(people),
    })
    new_stats += [{"game_id": game_id, **line} for line in home_lines + away_lines]

# Enter some games and stat lines twice, like a real data entry mistake
new_games += [dict(game) for game in random.sample(new_games, 6)]
new_stats += [dict(line) for line in random.sample(new_stats, 15)]
new_stats = [{"stat_id": str(10001 + i), **line} for i, line in enumerate(new_stats)]


# ---------- Save to the raw tables ----------
# In LIKE, each _ stands for one character, so '2___' means 2000 to 2999.
with engine.begin() as conn:
    conn.execute(text("DELETE FROM raw_player_stats WHERE stat_id LIKE '1____'"))
    conn.execute(text("DELETE FROM raw_games WHERE game_id LIKE '2___'"))
    conn.execute(text("DELETE FROM raw_players WHERE player_id LIKE '2___'"))
    pd.DataFrame(new_players).to_sql("raw_players", conn, if_exists="append", index=False)
    pd.DataFrame(new_games).to_sql("raw_games", conn, if_exists="append", index=False)
    pd.DataFrame(new_stats).to_sql("raw_player_stats", conn, if_exists="append", index=False)

print("Raw players added:", len(new_players))
print("Raw games added:", len(new_games))
print("Raw stat lines added:", len(new_stats))
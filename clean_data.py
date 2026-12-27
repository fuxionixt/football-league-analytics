import os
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

# ---------- Empty the clean tables so this file can be re-run ----------
with engine.begin() as conn:
    for table in ["player_stats", "games", "players", "teams"]:
        conn.execute(text(f"DELETE FROM {table}"))


# ---------- Helper functions ----------
def fix_caps(value):
    return value.title() if value.isupper() or value.islower() else value

def fix_name(name):
    if "," in name:
        last, first = name.split(", ")
        name = first + " " + last
    return fix_caps(name)

def to_inches(height):
    if "cm" in height:
        return round(float(height.replace("cm", "")) / 2.54)
    feet, inches = height.split("-")
    return int(feet) * 12 + int(inches)


# ---------- Teams ----------
teams = pd.read_sql("SELECT * FROM raw_teams", engine)
for col in teams.columns:
    teams[col] = teams[col].str.strip()

# Lansing has no ID, so give it the next free number
teams.loc[teams["team_name"] == "Lansing Lumberjacks", "team_id"] = "46"
teams["team_id"] = teams["team_id"].astype(int)

teams["team_name"] = teams["team_name"].apply(fix_caps)
teams["city"] = teams["city"].apply(fix_caps).replace("Saint Louis", "St. Louis")

conferences = {"N": "North", "S": "South", "E": "East", "W": "West"}
teams["conference"] = teams["conference"].str[0].str.upper().map(conferences)

capacity = (
    teams["stadium_capacity"]
    .str.replace(",", "")
    .str.replace(" seats", "")
    .str.replace("k", "000")
)
teams["stadium_capacity"] = pd.to_numeric(capacity, errors="coerce")

# Fix the values that can't be right
teams.loc[teams["stadium_capacity"] < 0, "stadium_capacity"] = None
teams.loc[teams["team_name"] == "Richmond Raptors", "stadium_capacity"] = 48000
teams.loc[teams["team_name"] == "Knoxville Knights", "stadium_capacity"] = 51000

teams = teams.drop_duplicates(subset="team_id").sort_values("team_id")
teams.to_sql("teams", engine, if_exists="append", index=False)
print("Teams saved:", len(teams))


# ---------- Players ----------
players = pd.read_sql("SELECT * FROM raw_players", engine)
for col in players.columns:
    players[col] = players[col].str.strip()

players["player_id"] = players["player_id"].astype(int)
players["full_name"] = players["full_name"].apply(fix_name)
players["position"] = (
    players["position"]
    .replace({"Running Back": "RB", "Quarterback": "QB"})
    .str.upper()
)
players["height_in"] = players["height"].apply(to_inches)
players["weight_lb"] = pd.to_numeric(
    players["weight"].str.replace(" lbs", ""), errors="coerce"
)

# If a player's team doesn't exist, leave the team empty
players["team_id"] = players["team_id"].astype(int)
players["team_id"] = players["team_id"].where(players["team_id"].isin(teams["team_id"]))

players = players.drop_duplicates(subset="player_id")
players = players[["player_id", "full_name", "team_id", "position", "height_in", "weight_lb"]]
players.to_sql("players", engine, if_exists="append", index=False)
print("Players saved:", len(players))


# ---------- Games ----------
games = pd.read_sql("SELECT * FROM raw_games", engine)
for col in games.columns:
    games[col] = games[col].str.strip()

# Read all three date styles as real dates
games["game_date"] = pd.to_datetime(games["game_date"], format="mixed").dt.date

# Turn the other columns into numbers. Blanks and "N/A" become missing
for col in ["game_id", "home_team_id", "away_team_id", "home_score", "away_score", "attendance"]:
    games[col] = pd.to_numeric(games[col].str.replace(",", ""), errors="coerce")

# A score can't be negative, so treat it as unknown
games.loc[games["home_score"] < 0, "home_score"] = None
games.loc[games["away_score"] < 0, "away_score"] = None

# A team can't play itself, so remove that game
games = games[games["home_team_id"] != games["away_team_id"]]

games = games.drop_duplicates(subset="game_id")
games.to_sql("games", engine, if_exists="append", index=False)
print("Games saved:", len(games))


# ---------- Player stats ----------
stats = pd.read_sql("SELECT * FROM raw_player_stats", engine)

# Turn every column into a number, removing " yds" first
for col in stats.columns:
    stats[col] = pd.to_numeric(stats[col].str.replace(" yds", ""), errors="coerce")

# 1120 receiving yards in one game is a typo for 112
stats.loc[stats["receiving_yards"] == 1120, "receiving_yards"] = 112

# Keep only real players and real games, one row per player per game
stats = stats[stats["player_id"].isin(players["player_id"])]
stats = stats[stats["game_id"].isin(games["game_id"])]
stats = stats.drop_duplicates(subset=["game_id", "player_id"])
stats = stats.drop(columns="stat_id")

stats.to_sql("player_stats", engine, if_exists="append", index=False)
print("Player stats:", len(stats))
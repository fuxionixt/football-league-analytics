"""Loads the NFL games, players and weekly stats files into MySQL.

Put games.csv, players.csv and one or more stats_player_week_<year>.csv files
in the data folder, then run this script.
It only touches tables whose names start with nfl_.
"""
import os
from getpass import getpass
from pathlib import Path

import pandas as pd
from sqlalchemy import URL, create_engine, text
from sqlalchemy.types import Text

DATA = Path(__file__).resolve().parent / "data"

# Set FOOTBALL_DB_PASSWORD, or type the password when asked
password = os.environ.get("FOOTBALL_DB_PASSWORD") or getpass("Password for football_user: ")
engine = create_engine(URL.create(
    "mysql+pymysql", username="football_user", password=password,
    host="localhost", database="football_db"))

# The files use short codes. current_code links a team that moved to where it is now.
TEAMS = {
    "ARI": "Arizona Cardinals", "ATL": "Atlanta Falcons", "BAL": "Baltimore Ravens",
    "BUF": "Buffalo Bills", "CAR": "Carolina Panthers", "CHI": "Chicago Bears",
    "CIN": "Cincinnati Bengals", "CLE": "Cleveland Browns", "DAL": "Dallas Cowboys",
    "DEN": "Denver Broncos", "DET": "Detroit Lions", "GB": "Green Bay Packers",
    "HOU": "Houston Texans", "IND": "Indianapolis Colts", "JAX": "Jacksonville Jaguars",
    "KC": "Kansas City Chiefs", "LA": "Los Angeles Rams", "LAC": "Los Angeles Chargers",
    "LV": "Las Vegas Raiders", "MIA": "Miami Dolphins", "MIN": "Minnesota Vikings",
    "NE": "New England Patriots", "NO": "New Orleans Saints", "NYG": "New York Giants",
    "NYJ": "New York Jets", "OAK": "Oakland Raiders", "PHI": "Philadelphia Eagles",
    "PIT": "Pittsburgh Steelers", "SD": "San Diego Chargers", "SEA": "Seattle Seahawks",
    "SF": "San Francisco 49ers", "STL": "St. Louis Rams", "TB": "Tampa Bay Buccaneers",
    "TEN": "Tennessee Titans", "WAS": "Washington Commanders",
}
MOVED = {"OAK": "LV", "SD": "LAC", "STL": "LA"}

CREATE_TABLES = [
    """
    CREATE TABLE IF NOT EXISTS nfl_teams (
        team_code     VARCHAR(3) PRIMARY KEY,
        team_name     VARCHAR(50) NOT NULL,
        current_code  VARCHAR(3) NOT NULL
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS nfl_players (
        player_id      VARCHAR(10) PRIMARY KEY,
        full_name      VARCHAR(60) NOT NULL,
        position       VARCHAR(5),
        height_in      INT,
        weight_lb      INT,
        birth_date     DATE,
        college        VARCHAR(150),
        latest_team    VARCHAR(3),
        rookie_season  INT,
        last_season    INT,
        draft_year     INT,
        draft_round    INT,
        draft_pick     INT,
        draft_team     VARCHAR(3),
        FOREIGN KEY (latest_team) REFERENCES nfl_teams (team_code),
        FOREIGN KEY (draft_team) REFERENCES nfl_teams (team_code),
        CHECK (height_in BETWEEN 48 AND 100),
        CHECK (weight_lb BETWEEN 100 AND 500)
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS nfl_games (
        game_id       VARCHAR(20) PRIMARY KEY,
        season        INT NOT NULL,
        game_type     VARCHAR(3) NOT NULL,
        week          INT NOT NULL,
        game_date     DATE NOT NULL,
        home_team     VARCHAR(3) NOT NULL,
        away_team     VARCHAR(3) NOT NULL,
        home_score    INT,
        away_score    INT,
        overtime      BOOLEAN,
        neutral_site  BOOLEAN NOT NULL,
        home_qb_id    VARCHAR(10),
        away_qb_id    VARCHAR(10),
        stadium       VARCHAR(100),
        roof          VARCHAR(10),
        surface       VARCHAR(20),
        temp_f        INT,
        wind_mph      INT,
        FOREIGN KEY (home_team) REFERENCES nfl_teams (team_code),
        FOREIGN KEY (away_team) REFERENCES nfl_teams (team_code),
        FOREIGN KEY (home_qb_id) REFERENCES nfl_players (player_id),
        FOREIGN KEY (away_qb_id) REFERENCES nfl_players (player_id),
        CHECK (home_team <> away_team),
        CHECK (home_score >= 0),
        CHECK (away_score >= 0),
        CHECK ((home_score IS NULL) = (away_score IS NULL))
    )
    """,
    # Yards can be negative (a player can lose ground), so only counts are checked
    """
    CREATE TABLE IF NOT EXISTS nfl_player_stats (
        game_id           VARCHAR(20),
        player_id         VARCHAR(10),
        team              VARCHAR(3) NOT NULL,
        attempts          INT,
        completions       INT,
        passing_yards     INT,
        passing_tds       INT,
        interceptions     INT,
        carries           INT,
        rushing_yards     INT,
        rushing_tds       INT,
        receptions        INT,
        receiving_yards   INT,
        receiving_tds     INT,
        PRIMARY KEY (game_id, player_id),
        FOREIGN KEY (game_id) REFERENCES nfl_games (game_id),
        FOREIGN KEY (player_id) REFERENCES nfl_players (player_id),
        FOREIGN KEY (team) REFERENCES nfl_teams (team_code),
        CHECK (completions BETWEEN 0 AND attempts),
        CHECK (passing_tds >= 0 AND rushing_tds >= 0 AND receiving_tds >= 0)
    )
    """,
]


def read_csv(name):
    """Reads every column as text. Only empty cells count as missing."""
    return pd.read_csv(DATA / name, dtype=str, keep_default_na=False, na_values=[""])


def save_raw(frame, table):
    frame.to_sql(table, engine, if_exists="replace", index=False,
                 dtype={column: Text() for column in frame.columns}, chunksize=1000)


def whole_number(column):
    return pd.to_numeric(column).astype("Int64")


raw_games = read_csv("games.csv")
raw_players = read_csv("players.csv")
stats_files = sorted(DATA.glob("stats_player_week_*.csv"))
if not stats_files:
    raise SystemExit(f"No stats_player_week_<year>.csv file found in {DATA}")
raw_stats = pd.concat([read_csv(path.name) for path in stats_files], ignore_index=True)
save_raw(raw_games, "nfl_raw_games")
save_raw(raw_players, "nfl_raw_players")
save_raw(raw_stats, "nfl_raw_player_stats")

teams = pd.DataFrame({"team_code": list(TEAMS), "team_name": list(TEAMS.values())})
teams["current_code"] = teams["team_code"].replace(MOVED)

codes = pd.concat([raw_games["home_team"], raw_games["away_team"],
                   raw_players["latest_team"], raw_players["draft_team"],
                   raw_stats["team"]]).dropna()
unknown = sorted(set(codes) - set(TEAMS))
if unknown:
    raise SystemExit(f"Unknown team codes, add them to TEAMS: {unknown}")

players = pd.DataFrame({
    "player_id": raw_players["gsis_id"],
    "full_name": raw_players["display_name"].str.strip(),
    "position": raw_players["position"],
    "height_in": whole_number(raw_players["height"]),
    "weight_lb": whole_number(raw_players["weight"]),
    "birth_date": pd.to_datetime(raw_players["birth_date"], format="%Y-%m-%d"),
    "college": raw_players["college_name"],
    "latest_team": raw_players["latest_team"],
    "draft_team": raw_players["draft_team"],
})
for column in ["rookie_season", "last_season", "draft_year", "draft_round", "draft_pick"]:
    players[column] = whole_number(raw_players[column])

# Weights such as 0, 18 or 1794 pounds are mistakes, so leave them empty
bad_weight = players["weight_lb"].notna() & ~players["weight_lb"].between(100, 500)
players.loc[bad_weight.fillna(False).astype(bool), "weight_lb"] = pd.NA

games = pd.DataFrame({
    "game_id": raw_games["game_id"],
    "game_type": raw_games["game_type"],
    "game_date": pd.to_datetime(raw_games["gameday"], format="%Y-%m-%d"),
    "home_team": raw_games["home_team"],
    "away_team": raw_games["away_team"],
    "overtime": whole_number(raw_games["overtime"]),
    "neutral_site": (raw_games["location"] == "Neutral").astype(int),
    "home_qb_id": raw_games["home_qb_id"],
    "away_qb_id": raw_games["away_qb_id"],
    "stadium": raw_games["stadium"].str.strip(),
    "roof": raw_games["roof"],
    "surface": raw_games["surface"].str.strip(),
    "temp_f": whole_number(raw_games["temp"]),
    "wind_mph": whole_number(raw_games["wind"]),
})
for column in ["season", "week", "home_score", "away_score"]:
    games[column] = whole_number(raw_games[column])

stats = raw_stats[["game_id", "player_id", "team"]].copy()
for column in ["attempts", "completions", "passing_yards", "passing_tds", "carries",
               "rushing_yards", "rushing_tds", "receptions", "receiving_yards", "receiving_tds"]:
    stats[column] = whole_number(raw_stats[column])
stats["interceptions"] = whole_number(raw_stats["passing_interceptions"])

with engine.begin() as connection:
    for statement in CREATE_TABLES:
        connection.execute(text(statement))
    # Empty the tables (children before the tables they point at), then refill
    for table in ["nfl_player_stats", "nfl_games", "nfl_players", "nfl_teams"]:
        connection.execute(text(f"DELETE FROM {table}"))
    teams.to_sql("nfl_teams", connection, if_exists="append", index=False)
    players.to_sql("nfl_players", connection, if_exists="append", index=False, chunksize=1000)
    games.to_sql("nfl_games", connection, if_exists="append", index=False, chunksize=1000)
    stats.to_sql("nfl_player_stats", connection, if_exists="append", index=False, chunksize=1000)

print(f"Teams: {len(teams)}  Players: {len(players)}  Games: {len(games)}  Player stats: {len(stats)}")
print(f"Bad weights left empty: {int(bad_weight.sum())}")

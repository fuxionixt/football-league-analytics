# Football League Analytics

A database project built with MySQL and pandas. It loads football data into MySQL, cleans it in Python, saves it to tables with proper types and keys, and answers questions with SQL.

It has two parts, kept in separate tables:

| Part | Data | What it shows |
|---|---|---|
| [A made-up league](#part-1-a-made-up-league) | Invented teams, players and results, with deliberate mistakes | Cleaning messy data |
| [The NFL](#part-2-the-nfl) | Real games from 1999 to 2026, players, and 2025 game-by-game stats | Working with larger, real data |

Both follow the same steps:

1. **Load:** the data goes into raw tables, where every column is text.
2. **Clean:** a Python script fixes the data and sets the types with pandas.
3. **Store:** the result goes into tables with keys and checks, so MySQL rejects duplicates and impossible values.
4. **Analyze:** SQL queries answer questions about teams and players.

## Part 1: A made-up league

The teams, players and results are made up, and the mistakes in the raw data are deliberate.

| Table | Raw rows | Clean rows |
|---|---|---|
| Teams | 51 | 46 |
| Players | 141 | 141 |
| Games | 244 | 236 |
| Player stats | 1,413 | 1,396 |

### What I cleaned

- **Duplicates:** repeated teams, games and stat lines were removed.
- **Dates:** three formats, such as 2025-09-07, 09/07/2025 and Sep 14, 2025, were turned into real dates.
- **Text:** extra spaces, mixed capitals and names written as Last, First were fixed.
- **Categories:** conferences written as N, Nrth or north all became North.
- **Units:** heights in feet or centimeters were all converted to inches.
- **Impossible values:** negative scores were set to missing, and a team playing itself was removed.

### Choices I made

- Two stadium capacities looked like typos, so I corrected them by estimate: Richmond from 4,800 to 48,000, and Knoxville from 510,000 to 51,000.
- One player had 1,120 receiving yards in a game. I treated it as a typo for 112.
- One team had no ID, so I gave it the next free number, 46.
- Values I could not work out were left empty instead of guessed.
- The 12 games with a missing score are left out of the standings.

### Results

#### Top of the standings

| Team | Wins | Losses | Point difference |
|---|---|---|---|
| Charleston Cannons | 9 | 1 | +208 |
| Hartford Hawks | 9 | 1 | +181 |
| Scranton Miners | 9 | 1 | +108 |
| Albany Anchors | 9 | 2 | +175 |
| Tulsa Tornadoes | 8 | 2 | +158 |

#### Most touchdowns

| Player | Position | Team | Touchdowns |
|---|---|---|---|
| Felix Thackeray | RB | Albany Anchors | 19 |
| Silas Norwell | WR | Charleston Cannons | 18 |
| Bruno Kingsolver | RB | Anchorage Avalanche | 17 |
| Darnell Thackeray | RB | Sioux Falls Storm | 17 |
| Elias Ashcroft | RB | Hartford Hawks | 17 |

## Part 2: The NFL

| Table | Rows | What is in it |
|---|---|---|
| `nfl_teams` | 35 | Team codes and names |
| `nfl_players` | 26,514 | Position, size, college and draft details |
| `nfl_games` | 7,548 | Scores, starting quarterbacks, stadium and weather |
| `nfl_player_stats` | 19,400 | One row per player per game in 2025 |

### How it was prepared

This data arrives much cleaner than the made-up league, so most of the work is typing and linking it.

- Every stat line is linked to a player and a game, and every starting quarterback to a player.
- Six impossible weights, such as 0 and 1,794 pounds, are left empty.
- There are 35 team codes for 32 teams, because three moved. Each old code is linked to the current one.
- The files only give team codes, so I added the names myself. Washington is shown as the Commanders in every season.

### Results

These use games played through December 28, 2026.

#### 2026 regular season, best records

| Team | Wins | Losses | Point difference |
|---|---|---|---|
| San Francisco 49ers | 13 | 2 | +137 |
| Buffalo Bills | 13 | 2 | +119 |
| Chicago Bears | 12 | 3 | +89 |
| Detroit Lions | 12 | 3 | +89 |
| Jacksonville Jaguars | 11 | 4 | +149 |
| Denver Broncos | 11 | 4 | +34 |

#### Most rushing and receiving touchdowns, 2025 regular season

| Player | Position | Team | Touchdowns |
|---|---|---|---|
| Jonathan Taylor | RB | IND | 20 |
| Jahmyr Gibbs | RB | DET | 18 |
| Christian McCaffrey | RB | SF | 17 |
| Derrick Henry | RB | BAL | 16 |
| Davante Adams | WR | LA | 14 |
| James Cook | RB | BUF | 14 |
| Josh Allen | QB | BUF | 14 |
| Josh Jacobs | RB | GB | 14 |

#### Most passing yards per game, 2025 regular season

Quarterbacks with at least 8 games in which they threw a pass.

| Player | Games | Yards per game |
|---|---|---|
| Matthew Stafford | 17 | 276.9 |
| Mac Jones | 8 | 268.9 |
| Jared Goff | 17 | 268.5 |
| Dak Prescott | 17 | 267.8 |
| Jacoby Brissett | 13 | 258.9 |

#### Also

- **Home-field advantage:** home teams won 60.1% of games in 1999 and 53.4% in 2025, not counting neutral sites.
- **Quarterback wins:** Tom Brady has the most as a starter since 1999, with 286 wins in 378 games, playoffs included.

## Files

| File | What it does |
|---|---|
| `create_tables.sql` | Creates the database and the made-up league's tables, and loads its first messy data |
| `clean_data.py` | Cleans the made-up league's raw data and fills its clean tables |
| `add_season.py` | Generates a messy 10-week season |
| `analysis.sql` | Made-up league: standings, touchdown leaders, passing leaders and attendance |
| `load_nfl.py` | Loads and cleans the NFL files |
| `nfl_analysis.sql` | NFL: standings, home-field advantage, quarterback wins, size by position, touchdown and passing leaders |

## Run it yourself

You need Python 3 and MySQL 8.0.16 or newer.

### Set up

1. In `create_tables.sql`, replace `choose_a_password` with a password of your own, then run the file as the MySQL root user (for example in MySQL Workbench). If `football_user` already exists, its password is not changed.
2. Install the Python packages:

   ```bash
   pip install pandas sqlalchemy "pymysql[rsa]"
   ```

The Python scripts ask for the `football_user` password, unless you set it in the `FOOTBALL_DB_PASSWORD` environment variable.

### The made-up league

1. Run the scripts:

   ```bash
   python clean_data.py
   python add_season.py
   python clean_data.py
   ```

   `clean_data.py` runs twice because `add_season.py` needs the clean teams first.

2. Run the queries in `analysis.sql`.

### The NFL

The data files are not stored in this repository.

1. Download them into a `data` folder:

   ```bash
   mkdir -p data
   base=https://github.com/nflverse/nflverse-data/releases/download
   curl -L -o data/games.csv "$base/schedules/games.csv"
   curl -L -o data/players.csv "$base/players/players.csv"
   curl -L -o data/stats_player_week_2025.csv "$base/stats_player/stats_player_week_2025.csv"
   ```

2. Load them:

   ```bash
   python load_nfl.py
   ```

3. Run the queries in `nfl_analysis.sql`.

The published files are updated over time, so your numbers may differ from the ones above.

## Data credit

The NFL data comes from [nflverse](https://github.com/nflverse/nflverse-data) and is licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The games data is maintained by [Lee Sharpe](https://github.com/nflverse/nfldata). This project changes the data as described under [How it was prepared](#how-it-was-prepared).

## Tools

MySQL, Python, pandas, SQLAlchemy

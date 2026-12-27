# Football League Analytics

A database project built with MySQL and pandas. It loads messy football data into MySQL, cleans it in Python, saves it to tables with proper types and keys, and answers questions about the league with SQL.

The teams, players and results are made up, and the mistakes in the raw data are deliberate.

## How it works

1. **Load:** the messy data goes into four raw tables, where every column is text.
2. **Clean:** clean_data.py fixes the data with pandas.
3. **Store:** the clean data goes into four tables with keys and checks, so MySQL rejects duplicates and impossible values.
4. **Analyze:** analysis.sql answers questions about teams and players.

| Table | Raw rows | Clean rows |
|---|---|---|
| Teams | 51 | 46 |
| Players | 141 | 141 |
| Games | 244 | 236 |
| Player stats | 1,413 | 1,396 |

## What I cleaned

- **Duplicates:** repeated teams, games and stat lines were removed.
- **Dates:** three formats, such as 2025-09-07, 09/07/2025 and Sep 14, 2025, were turned into real dates.
- **Text:** extra spaces, mixed capitals and names written as Last, First were fixed.
- **Categories:** conferences written as N, Nrth or north all became North.
- **Units:** heights in feet or centimeters were all converted to inches.
- **Impossible values:** negative scores were set to missing, and a team playing itself was removed.

## Choices I made

- Two stadium capacities looked like typos, so I corrected them by estimate: Richmond from 4,800 to 48,000, and Knoxville from 510,000 to 51,000.
- One player had 1,120 receiving yards in a game. I treated it as a typo for 112.
- One team had no ID, so I gave it the next free number, 46.
- Values I could not work out were left empty instead of guessed.
- The 12 games with a missing score are left out of the standings.

## Results

### Top of the standings

| Team | Wins | Losses | Point difference |
|---|---|---|---|
| Charleston Cannons | 9 | 1 | +208 |
| Hartford Hawks | 9 | 1 | +181 |
| Scranton Miners | 9 | 1 | +108 |
| Albany Anchors | 9 | 2 | +175 |
| Tulsa Tornadoes | 8 | 2 | +158 |

### Most touchdowns

| Player | Position | Team | Touchdowns |
|---|---|---|---|
| Felix Thackeray | RB | Albany Anchors | 19 |
| Silas Norwell | WR | Charleston Cannons | 18 |
| Bruno Kingsolver | RB | Anchorage Avalanche | 17 |
| Darnell Thackeray | RB | Sioux Falls Storm | 17 |
| Elias Ashcroft | RB | Hartford Hawks | 17 |

## Files

| File | What it does |
|---|---|
| `create_tables.sql` | Creates the database and tables, and loads the first messy data |
| `clean_data.py` | Cleans the raw data and fills the clean tables |
| `add_season.py` | Generates a messy 10-week season |
| `analysis.sql` | Standings, touchdown leaders, passing leaders and attendance |

## Run it yourself

You need Python 3 and MySQL 8.0.16 or newer.

1. In `create_tables.sql`, replace `choose_a_password` with a password of your own, then run the file as the MySQL root user (for example in MySQL Workbench). If `football_user` already exists, its password is not changed.
2. Install the Python packages:

   ```bash
   pip install pandas sqlalchemy "pymysql[rsa]"
   ```

3. Run the scripts. Each one asks for the `football_user` password, unless you set it in the `FOOTBALL_DB_PASSWORD` environment variable.

   ```bash
   python clean_data.py
   python add_season.py
   python clean_data.py
   ```

   `clean_data.py` runs twice because `add_season.py` needs the clean teams first.

4. Run the queries in `analysis.sql`.

## Tools

MySQL, Python, pandas, SQLAlchemy

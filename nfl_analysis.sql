USE football_db;

-- 1. Standings for the 2026 regular season (games played so far)
WITH results AS (
    SELECT home_team AS team_code, home_score AS scored, away_score AS allowed
    FROM nfl_games
    WHERE season = 2026 AND game_type = 'REG' AND home_score IS NOT NULL
    UNION ALL
    SELECT away_team, away_score, home_score
    FROM nfl_games
    WHERE season = 2026 AND game_type = 'REG' AND home_score IS NOT NULL
)
SELECT t.team_name,
       SUM(r.scored > r.allowed) AS wins,
       SUM(r.scored < r.allowed) AS losses,
       SUM(r.scored = r.allowed) AS ties,
       SUM(r.scored - r.allowed) AS point_difference
FROM results r
JOIN nfl_teams t ON t.team_code = r.team_code
GROUP BY t.team_name
ORDER BY (SUM(r.scored > r.allowed) + 0.5 * SUM(r.scored = r.allowed)) / COUNT(*) DESC,
         point_difference DESC, t.team_name;

-- 2. Home-field advantage by season (neutral sites left out)
SELECT season,
       COUNT(*) AS games,
       ROUND(100 * AVG(home_score > away_score), 1) AS home_win_percent,
       ROUND(AVG(home_score - away_score), 2) AS average_home_margin
FROM nfl_games
WHERE home_score IS NOT NULL AND NOT neutral_site
GROUP BY season
ORDER BY season;

-- 3. Starting quarterbacks with the most wins since 1999, playoffs included
WITH starts AS (
    SELECT home_qb_id AS player_id, home_score > away_score AS won
    FROM nfl_games
    WHERE home_score IS NOT NULL
    UNION ALL
    SELECT away_qb_id, away_score > home_score
    FROM nfl_games
    WHERE home_score IS NOT NULL
)
SELECT p.full_name,
       COUNT(*) AS starts,
       SUM(s.won) AS wins,
       ROUND(100 * AVG(s.won), 1) AS win_percent
FROM starts s
JOIN nfl_players p ON p.player_id = s.player_id
GROUP BY p.player_id, p.full_name
ORDER BY wins DESC, p.full_name
LIMIT 10;

-- 4. Average size by position, for players active in 2026
SELECT position,
       COUNT(*) AS players,
       ROUND(AVG(height_in), 1) AS average_height_in,
       ROUND(AVG(weight_lb), 1) AS average_weight_lb
FROM nfl_players
WHERE last_season = 2026 AND position IS NOT NULL
GROUP BY position
ORDER BY average_weight_lb DESC;

-- 5. Most rushing and receiving touchdowns, 2025 regular season (top 5, ties included)
WITH totals AS (
    SELECT p.full_name,
           p.position,
           GROUP_CONCAT(DISTINCT s.team ORDER BY s.team) AS team,
           SUM(s.rushing_tds + s.receiving_tds) AS touchdowns
    FROM nfl_player_stats s
    JOIN nfl_games g ON g.game_id = s.game_id
    JOIN nfl_players p ON p.player_id = s.player_id
    WHERE g.season = 2025 AND g.game_type = 'REG'
    GROUP BY p.player_id, p.full_name, p.position
),
ranked AS (
    SELECT totals.*, RANK() OVER (ORDER BY touchdowns DESC) AS place
    FROM totals
)
SELECT full_name, position, team, touchdowns
FROM ranked
WHERE place <= 5
ORDER BY touchdowns DESC, full_name;

-- 6. Quarterback passing yards per game, 2025 regular season
--    (games with at least one pass, and at least 8 such games)
SELECT p.full_name,
       COUNT(*) AS games,
       SUM(s.passing_yards) AS passing_yards,
       ROUND(AVG(s.passing_yards), 1) AS yards_per_game
FROM nfl_player_stats s
JOIN nfl_games g ON g.game_id = s.game_id
JOIN nfl_players p ON p.player_id = s.player_id
WHERE g.season = 2025 AND g.game_type = 'REG' AND p.position = 'QB' AND s.attempts > 0
GROUP BY p.player_id, p.full_name
HAVING COUNT(*) >= 8
ORDER BY yards_per_game DESC, p.full_name
LIMIT 10;

USE football_db;

-- 1. Standings: wins, losses and point difference for each team
WITH team_games AS (
    SELECT home_team_id AS team_id, home_score AS points_for, away_score AS points_against
    FROM games
    WHERE home_score IS NOT NULL AND away_score IS NOT NULL
    UNION ALL
    SELECT away_team_id, away_score, home_score
    FROM games
    WHERE home_score IS NOT NULL AND away_score IS NOT NULL
)
SELECT
    t.team_name,
    SUM(tg.points_for > tg.points_against) AS wins,
    SUM(tg.points_for < tg.points_against) AS losses,
    SUM(tg.points_for - tg.points_against) AS point_difference
FROM team_games AS tg
JOIN teams AS t ON t.team_id = tg.team_id
GROUP BY t.team_id, t.team_name
ORDER BY wins DESC, losses, point_difference DESC;

-- 2. Top 5 players by touchdowns
SELECT
    p.full_name,
    p.position,
    t.team_name,
    SUM(s.touchdowns) AS total_touchdowns
FROM player_stats AS s
JOIN players AS p ON p.player_id = s.player_id
JOIN teams AS t ON t.team_id = p.team_id
GROUP BY p.player_id, p.full_name, p.position, t.team_name
ORDER BY total_touchdowns DESC, p.full_name
LIMIT 5;

-- 3. Quarterbacks ranked by passing yards per game
SELECT
    RANK() OVER (ORDER BY AVG(s.passing_yards) DESC) AS passing_rank,
    p.full_name,
    COUNT(*) AS games_played,
    ROUND(AVG(s.passing_yards), 1) AS passing_yards_per_game
FROM player_stats AS s
JOIN players AS p ON p.player_id = s.player_id
WHERE p.position = 'QB'
GROUP BY p.player_id, p.full_name
ORDER BY passing_rank;

-- 4. How full was the stadium at each game?
SELECT
    g.game_date,
    t.team_name AS home_team,
    g.attendance,
    t.stadium_capacity,
    ROUND(100 * g.attendance / t.stadium_capacity, 1) AS percent_full
FROM games AS g
JOIN teams AS t ON t.team_id = g.home_team_id
WHERE g.attendance IS NOT NULL
  AND t.stadium_capacity IS NOT NULL
ORDER BY percent_full DESC;

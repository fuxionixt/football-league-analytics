-- Creates the database, the user, the tables and the first messy data.
-- Run this once, as the MySQL root user, on a server that has no football_db yet.
-- Replace choose_a_password with your own password before running.

CREATE DATABASE football_db;
USE football_db;

CREATE USER IF NOT EXISTS 'football_user'@'localhost' IDENTIFIED BY 'choose_a_password';
GRANT ALL PRIVILEGES ON football_db.* TO 'football_user'@'localhost';

-- ---------- Raw tables: every column is text ----------

CREATE TABLE raw_teams (
    team_id           VARCHAR(20),
    team_name         VARCHAR(100),
    city              VARCHAR(100),
    conference        VARCHAR(30),
    stadium_capacity  VARCHAR(30)
);

INSERT INTO raw_teams VALUES
('1', 'Omaha Outlaws', 'Omaha', 'North', '68500'),
('2', 'tucson thunder', 'Tucson', 'SOUTH', '61,200'),
('3', ' Boise Bison', 'Boise', 'N', '54000'),
('3', 'Boise Bison', 'Boise', 'North', '54000'),
('4', 'Savannah Sharks', 'savannah', 'South', 'N/A'),
('5', 'Albany Anchors', 'Albany', 'east', '47,250'),
('6', 'FRESNO FALCONS', 'Fresno', 'W', '52800'),
('7', 'Wichita Wolves ', 'Wichita', 'North', '49900'),
('8', 'Reno Rattlers', 'RENO', 'West', ''),
('9', 'Spokane Spartans', 'Spokane', 'Nrth', '58300'),
('10', 'Mobile Mariners', 'Mobile', 'South', NULL),
('11', 'toledo titans', 'toledo', 'EAST', '44100'),
('12', 'Tulsa Tornadoes', 'Tulsa', 'S', '63,750'),
('13', 'Madison Monarchs', 'Madison', 'north', '51200 '),
('14', 'Richmond Raptors', 'Richmond', 'East', '4800'),
('15', ' Eugene Eagles', 'Eugene ', 'West', '55500'),
('16', 'Chattanooga Chargers', 'Chattanooga', 'South', '46500.00'),
('17', 'Syracuse Stallions', 'Syracuse', 'E', '49,800'),
('18', 'Des Moines Dragons', 'Des Moines', 'North', '52000 seats'),
('19', 'El Paso Scorpions', 'El Paso', 'SOUTH', '60100'),
('20', 'Sacramento Suns', 'Sacramento', 'West', '71200'),
('21', 'Knoxville Knights', 'Knoxville', 'South', '510000'),
('22', 'Providence Pilots', 'Providence', 'east ', '45600'),
('23', 'Fargo Frost', 'Fargo', 'N', 'TBD'),
('24', 'Bakersfield Bandits', 'Bakersfield', 'west', '50,050'),
('25', 'Little Rock Rockets', 'Little Rock', 'South', '53900'),
('26', 'Hartford Hawks', 'hartford', 'East', '-1'),
('27', 'Sioux Falls Storm', 'Sioux Falls', 'North', '42000'),
('28', 'Santa Fe Sidewinders', 'Santa Fe', 'W', ' 39,500 '),
('29', 'Baton Rouge Bayou Kings', 'Baton Rouge', 'South', '66400'),
('30', 'Burlington Blizzard', 'Burlington', 'East', NULL),
('31', 'Lincoln Lynx', 'Lincoln', 'NORTH', '57700'),
('32', 'Salem Sasquatch', 'Salem', 'West', '41250'),
('33', 'Coeur d''Alene Cougars', 'Coeur d''Alene', 'North', '38900'),
('34', 'Charleston Cannons', 'Charleston', 'south', '59000'),
('35', 'Portland Pioneers', 'Portland', 'East', '47000'),
('36', 'Portland Pines', 'Portland', 'West', '62300'),
('37', 'St. Louis Stingers', 'Saint Louis', 'North', '67800'),
('38', 'Anchorage Avalanche', 'Anchorage', 'West', '35500'),
('39', 'Pensacola Pelicans', 'Pensacola', 'S', 'N/A'),
('040', 'Allentown Iron', 'Allentown', 'East', '43300'),
('41', 'Duluth Ice Dogs', 'Duluth', 'North', '40,800'),
('42', 'Boulder Bighorns', 'Boulder', 'West', '54k'),
('43', 'Augusta Aces', 'Augusta', '', '48600'),
('44', 'Scranton Miners', 'Scranton', 'East', '44900'),
('45', 'Rapid City Rangers', 'Rapid City', NULL, '37200'),
(NULL, 'Lansing Lumberjacks', 'Lansing', 'North', '50500'),
('1', 'OMAHA OUTLAWS', 'Omaha', 'North', '68500'),
('12', 'Tulsa Tornados', 'Tulsa', 'South', '63750'),
('20', 'Sacramento Suns', 'Sacramento', 'West', '71200'),
('37', 'St Louis Stingers', 'St. Louis', 'N', '67,800');

CREATE TABLE raw_players (
    player_id  VARCHAR(20),
    full_name  VARCHAR(100),
    team_id    VARCHAR(20),
    position   VARCHAR(30),
    height     VARCHAR(20),
    weight     VARCHAR(20)
);

INSERT INTO raw_players VALUES
('101', 'Marcus Vantreese', '1', 'QB', '6-3', '221'),
('102', 'dario halloway', '1', 'wr', '6-0', '198 lbs'),
('103', 'Quillfeather, Nolan', '2', 'Running Back', '5-11', '214'),
('104', 'Silas Rookwood', '3', 'QB', '193 cm', 'N/A'),
('105', 'Keon Lockridge', '4', 'LB', '6-2', '238'),
('106', 'Hugo Pemberly', '99', 'WR', '6-1', '205'),
('107', 'Dario Kettering', '5', 'QB', '6-4', '225'),
('108', 'jamal vasquero', '5', 'WR', '6-1', '202 lbs'),
('109', 'Tobias Grantley', '6', 'QB', '6-2', '218'),
('110', 'Emeka Northcutt', '6', 'RB', '5-10', '212'),
('111', 'Halloway, Andre', '7', 'Quarterback', '6-3', '220'),
('112', 'Leif Oduya', '7', 'WR', '185 cm', '196'),
('113', 'Caleb Stanhope', '9', 'QB', '6-5', '231'),
('114', 'Ruben Farrow', '9', 'rb', '5-11', '208'),
('115', 'Silas Hawthorne', '15', 'QB', '6-2', '215'),
('116', 'KEON BRIXTON', '15', 'TE', '6-5', '248'),
('117', 'Nolan Ashcombe', '16', 'QB', '6-3', 'N/A'),
('118', 'Hugo Larkspur', '16', 'WR', '6-0', '194');

CREATE TABLE raw_games (
    game_id       VARCHAR(20),
    game_date     VARCHAR(30),
    home_team_id  VARCHAR(20),
    away_team_id  VARCHAR(20),
    home_score    VARCHAR(20),
    away_score    VARCHAR(20),
    attendance    VARCHAR(30)
);

INSERT INTO raw_games VALUES
('1001', '2025-09-07', '5', '6', '24', '17', '41,300'),
('1002', '09/07/2025', '7', '9', '31', '28', '45210'),
('1003', 'Sep 14, 2025', '11', '13', '20', '', '38900'),
('1004', '2025-09-14', '15', '16', '13', '27', 'N/A'),
('1005', '2025-09-21', '6', '7', '35', '10', '50120'),
('1005', '09/21/2025', '6', '7', '35', '10', '50,120'),
('1006', '2025-09-21', '9', '5', '-7', '21', '52000'),
('1007', '2025-09-28', '13', '13', '14', '17', '47800');

CREATE TABLE raw_player_stats (
    stat_id          VARCHAR(20),
    game_id          VARCHAR(20),
    player_id        VARCHAR(20),
    passing_yards    VARCHAR(20),
    rushing_yards    VARCHAR(20),
    receiving_yards  VARCHAR(20),
    touchdowns       VARCHAR(20)
);

INSERT INTO raw_player_stats VALUES
('1', '1001', '107', '245', '12', '0', '1'),
('2', '1001', '108', '0', '0', '96', '1'),
('3', '1001', '109', '198', '5', '0', '0'),
('4', '1001', '110', '0', '104 yds', '22', '2'),
('5', '1002', '111', '312', '8', '0', '1'),
('6', '1002', '112', '0', '0', '141', '2'),
('7', '1002', '113', '276', '-3', '0', '0'),
('8', '1002', '114', '0', '118', '', '3'),
('9', '1004', '115', '167', '21', '0', '0'),
('10', '1004', '116', '0', '0', '58', '1'),
('11', '1004', '117', '289', '0', '0', 'N/A'),
('12', '1004', '118', '0', '0', '1120', '2'),
('13', '1005', '109', '254', '17', '0', '1'),
('14', '1005', '110', '0', '131', '40', '3'),
('15', '1005', '111', '188', '0', '0', '0'),
('16', '1005', '112', '0', '0', '73', '1'),
('17', '1001', '107', '245', '12', '0', '1'),
('18', '1002', '999', '0', '45', '12', '0');

-- ---------- Clean tables: typed columns, keys and checks ----------

CREATE TABLE teams (
    team_id           INT PRIMARY KEY,
    team_name         VARCHAR(100) NOT NULL,
    city              VARCHAR(100) NOT NULL,
    conference        ENUM('North', 'South', 'East', 'West'),
    stadium_capacity  INT
);

CREATE TABLE players (
    player_id  INT PRIMARY KEY,
    full_name  VARCHAR(100) NOT NULL,
    team_id    INT,
    position   VARCHAR(5) NOT NULL,
    height_in  INT,
    weight_lb  INT,
    FOREIGN KEY (team_id) REFERENCES teams (team_id)
);

CREATE TABLE games (
    game_id       INT PRIMARY KEY,
    game_date     DATE NOT NULL,
    home_team_id  INT NOT NULL,
    away_team_id  INT NOT NULL,
    home_score    INT,
    away_score    INT,
    attendance    INT,
    FOREIGN KEY (home_team_id) REFERENCES teams (team_id),
    FOREIGN KEY (away_team_id) REFERENCES teams (team_id),
    CHECK (home_team_id <> away_team_id),
    CHECK (home_score >= 0),
    CHECK (away_score >= 0)
);

CREATE TABLE player_stats (
    game_id          INT,
    player_id        INT,
    passing_yards    INT,
    rushing_yards    INT,
    receiving_yards  INT,
    touchdowns       INT,
    PRIMARY KEY (game_id, player_id),
    FOREIGN KEY (game_id) REFERENCES games (game_id),
    FOREIGN KEY (player_id) REFERENCES players (player_id)
);

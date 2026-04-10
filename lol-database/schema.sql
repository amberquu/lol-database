-- ============================================================
--  League of Legends Database System
--  Author: Caiyu Qu | github.com/amberquu
-- ============================================================

CREATE DATABASE IF NOT EXISTS lol_db;
USE lol_db;

-- ── Champions ──────────────────────────────────────────────
CREATE TABLE champions (
    champion_id   INT PRIMARY KEY AUTO_INCREMENT,
    name          VARCHAR(50)  NOT NULL,
    role          ENUM('Top','Jungle','Mid','ADC','Support') NOT NULL,
    damage_type   ENUM('Physical','Magic','Mixed') NOT NULL,
    difficulty    TINYINT      NOT NULL CHECK (difficulty BETWEEN 1 AND 10)
);

-- ── Items ──────────────────────────────────────────────────
CREATE TABLE items (
    item_id    INT PRIMARY KEY AUTO_INCREMENT,
    name       VARCHAR(80)  NOT NULL,
    cost       INT          NOT NULL,
    category   ENUM('Damage','Tank','Support','Jungle','Boot') NOT NULL
);

-- ── Players ────────────────────────────────────────────────
CREATE TABLE players (
    player_id   INT PRIMARY KEY AUTO_INCREMENT,
    summoner    VARCHAR(50) UNIQUE NOT NULL,
    rank_tier   ENUM('Iron','Bronze','Silver','Gold','Platinum','Diamond','Master','Grandmaster','Challenger'),
    rank_lp     INT DEFAULT 0,
    region      VARCHAR(10) DEFAULT 'KR'
);

-- ── Matches ────────────────────────────────────────────────
CREATE TABLE matches (
    match_id    BIGINT PRIMARY KEY,
    played_at   DATETIME NOT NULL,
    duration    INT      NOT NULL COMMENT 'seconds',
    patch       VARCHAR(8) NOT NULL
);

-- ── Match Participants (fact table) ───────────────────────
CREATE TABLE match_participants (
    id            INT PRIMARY KEY AUTO_INCREMENT,
    match_id      BIGINT NOT NULL,
    player_id     INT    NOT NULL,
    champion_id   INT    NOT NULL,
    team          TINYINT NOT NULL CHECK (team IN (1,2)),
    win           TINYINT NOT NULL CHECK (win IN (0,1)),
    kills         TINYINT DEFAULT 0,
    deaths        TINYINT DEFAULT 0,
    assists       TINYINT DEFAULT 0,
    cs            SMALLINT DEFAULT 0,
    gold_earned   INT DEFAULT 0,
    damage_dealt  INT DEFAULT 0,
    FOREIGN KEY (match_id)    REFERENCES matches(match_id),
    FOREIGN KEY (player_id)   REFERENCES players(player_id),
    FOREIGN KEY (champion_id) REFERENCES champions(champion_id)
);

-- ── Champion Item Builds ───────────────────────────────────
CREATE TABLE participant_items (
    id             INT PRIMARY KEY AUTO_INCREMENT,
    participant_id INT NOT NULL,
    item_id        INT NOT NULL,
    slot           TINYINT CHECK (slot BETWEEN 1 AND 6),
    FOREIGN KEY (participant_id) REFERENCES match_participants(id),
    FOREIGN KEY (item_id)        REFERENCES items(item_id)
);

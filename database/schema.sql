-- CLOWNOPS MySQL 8.0+ Schema
-- Less work. More chaos. Zero chill.

CREATE DATABASE IF NOT EXISTS clownops CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE clownops;

CREATE TABLE IF NOT EXISTS events (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(120) NOT NULL,
  host_nickname VARCHAR(50) NOT NULL,
  room_code CHAR(6) NOT NULL,
  host_token_hash VARCHAR(128) NOT NULL,
  status VARCHAR(24) NOT NULL DEFAULT 'lobby',
  teams_allocated TINYINT(1) NOT NULL DEFAULT 0,
  team_count INT NOT NULL DEFAULT 4,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY uq_events_room_code (room_code),
  INDEX idx_events_status (status)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS teams (
  id INT AUTO_INCREMENT PRIMARY KEY,
  event_id INT NOT NULL,
  name VARCHAR(60) NOT NULL,
  color_hex VARCHAR(16) NOT NULL DEFAULT '#8b5cf6',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_teams_event FOREIGN KEY (event_id) REFERENCES events(id) ON DELETE CASCADE,
  UNIQUE KEY uq_teams_event_name (event_id, name),
  INDEX idx_teams_event (event_id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS players (
  id INT AUTO_INCREMENT PRIMARY KEY,
  event_id INT NOT NULL,
  nickname VARCHAR(40) NOT NULL,
  session_token VARCHAR(128) NOT NULL,
  is_connected TINYINT(1) NOT NULL DEFAULT 1,
  last_seen_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_players_event FOREIGN KEY (event_id) REFERENCES events(id) ON DELETE CASCADE,
  UNIQUE KEY uq_players_session_token (session_token),
  UNIQUE KEY uq_players_event_nickname (event_id, nickname),
  INDEX idx_players_event (event_id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS team_members (
  id INT AUTO_INCREMENT PRIMARY KEY,
  event_id INT NOT NULL,
  team_id INT NOT NULL,
  player_id INT NOT NULL,
  assigned_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_tm_event FOREIGN KEY (event_id) REFERENCES events(id) ON DELETE CASCADE,
  CONSTRAINT fk_tm_team FOREIGN KEY (team_id) REFERENCES teams(id) ON DELETE CASCADE,
  CONSTRAINT fk_tm_player FOREIGN KEY (player_id) REFERENCES players(id) ON DELETE CASCADE,
  UNIQUE KEY uq_tm_event_player (event_id, player_id),
  INDEX idx_tm_team (team_id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS missions (
  id INT AUTO_INCREMENT PRIMARY KEY,
  mode VARCHAR(32) NOT NULL,
  title VARCHAR(120) NOT NULL,
  prompt_text TEXT NOT NULL,
  clues_json TEXT NULL,
  options_json TEXT NULL,
  correct_answer VARCHAR(255) NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_missions_mode (mode)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS game_rounds (
  id INT AUTO_INCREMENT PRIMARY KEY,
  event_id INT NOT NULL,
  round_number INT NOT NULL,
  mode VARCHAR(32) NOT NULL,
  mission_id INT NULL,
  status VARCHAR(24) NOT NULL DEFAULT 'active',
  duration_seconds INT NOT NULL DEFAULT 60,
  started_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  ends_at DATETIME NOT NULL,
  ended_at DATETIME NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_rounds_event FOREIGN KEY (event_id) REFERENCES events(id) ON DELETE CASCADE,
  CONSTRAINT fk_rounds_mission FOREIGN KEY (mission_id) REFERENCES missions(id) ON DELETE SET NULL,
  UNIQUE KEY uq_rounds_event_num (event_id, round_number),
  INDEX idx_rounds_event_status (event_id, status)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS player_roles (
  id INT AUTO_INCREMENT PRIMARY KEY,
  round_id INT NOT NULL,
  player_id INT NOT NULL,
  role_name VARCHAR(40) NOT NULL,
  private_clue TEXT NOT NULL,
  is_chaos_agent TINYINT(1) NOT NULL DEFAULT 0,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_roles_round FOREIGN KEY (round_id) REFERENCES game_rounds(id) ON DELETE CASCADE,
  CONSTRAINT fk_roles_player FOREIGN KEY (player_id) REFERENCES players(id) ON DELETE CASCADE,
  UNIQUE KEY uq_roles_round_player (round_id, player_id),
  INDEX idx_roles_round (round_id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS submissions (
  id INT AUTO_INCREMENT PRIMARY KEY,
  round_id INT NOT NULL,
  player_id INT NOT NULL,
  team_id INT NULL,
  submission_scope_key VARCHAR(64) NOT NULL,
  content TEXT NOT NULL,
  is_correct TINYINT(1) NULL,
  submitted_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_sub_round FOREIGN KEY (round_id) REFERENCES game_rounds(id) ON DELETE CASCADE,
  CONSTRAINT fk_sub_player FOREIGN KEY (player_id) REFERENCES players(id) ON DELETE CASCADE,
  CONSTRAINT fk_sub_team FOREIGN KEY (team_id) REFERENCES teams(id) ON DELETE SET NULL,
  UNIQUE KEY uq_sub_round_scope (round_id, submission_scope_key),
  INDEX idx_sub_round (round_id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS votes (
  id INT AUTO_INCREMENT PRIMARY KEY,
  round_id INT NOT NULL,
  voter_id INT NOT NULL,
  target_player_id INT NULL,
  target_submission_id INT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_votes_round FOREIGN KEY (round_id) REFERENCES game_rounds(id) ON DELETE CASCADE,
  CONSTRAINT fk_votes_voter FOREIGN KEY (voter_id) REFERENCES players(id) ON DELETE CASCADE,
  CONSTRAINT fk_votes_target_player FOREIGN KEY (target_player_id) REFERENCES players(id) ON DELETE CASCADE,
  CONSTRAINT fk_votes_target_sub FOREIGN KEY (target_submission_id) REFERENCES submissions(id) ON DELETE CASCADE,
  UNIQUE KEY uq_votes_round_voter (round_id, voter_id),
  INDEX idx_votes_round (round_id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS scores (
  id INT AUTO_INCREMENT PRIMARY KEY,
  event_id INT NOT NULL,
  round_id INT NOT NULL,
  player_id INT NULL,
  team_id INT NULL,
  points INT NOT NULL,
  reason VARCHAR(160) NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_scores_event FOREIGN KEY (event_id) REFERENCES events(id) ON DELETE CASCADE,
  CONSTRAINT fk_scores_round FOREIGN KEY (round_id) REFERENCES game_rounds(id) ON DELETE CASCADE,
  CONSTRAINT fk_scores_player FOREIGN KEY (player_id) REFERENCES players(id) ON DELETE CASCADE,
  CONSTRAINT fk_scores_team FOREIGN KEY (team_id) REFERENCES teams(id) ON DELETE CASCADE,
  INDEX idx_scores_event (event_id),
  INDEX idx_scores_round (round_id)
) ENGINE=InnoDB;

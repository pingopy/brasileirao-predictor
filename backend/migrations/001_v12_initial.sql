-- PostgreSQL 16. Aplicacao manual unica, somente apos backup e revisao.
-- Nao altera public.matches nem copia dados antigos.
BEGIN;
CREATE SCHEMA predictor_v12;

CREATE TABLE predictor_v12.schema_migrations (
    version integer PRIMARY KEY,
    applied_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE predictor_v12.teams (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    source text NOT NULL CHECK (btrim(source) <> ''),
    source_team_id text NOT NULL CHECK (btrim(source_team_id) <> ''),
    name text NOT NULL CHECK (btrim(name) <> ''),
    UNIQUE (source, source_team_id)
);

CREATE TABLE predictor_v12.players (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    source text NOT NULL CHECK (btrim(source) <> ''),
    source_player_id text NOT NULL CHECK (btrim(source_player_id) <> ''),
    name text NOT NULL CHECK (btrim(name) <> ''),
    birth_year integer CHECK (birth_year BETWEEN 1900 AND 2100),
    UNIQUE (source, source_player_id)
);

CREATE TABLE predictor_v12.import_batches (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    competition text NOT NULL CHECK (competition = 'BRA-Serie A'),
    season integer NOT NULL CHECK (season BETWEEN 2022 AND 2026),
    source text NOT NULL CHECK (btrim(source) <> ''),
    source_url text NOT NULL CHECK (btrim(source_url) <> ''),
    file_sha256 text NOT NULL CHECK (file_sha256 ~ '^[0-9a-f]{64}$'),
    retrieved_at timestamptz NOT NULL,
    imported_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (id, competition, season)
);

CREATE TABLE predictor_v12.matches (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    competition text NOT NULL CHECK (competition = 'BRA-Serie A'),
    season integer NOT NULL CHECK (season BETWEEN 2022 AND 2026),
    source text NOT NULL CHECK (btrim(source) <> ''),
    source_match_id text NOT NULL CHECK (btrim(source_match_id) <> ''),
    match_date date NOT NULL,
    round integer CHECK (round > 0),
    home_team_id bigint NOT NULL REFERENCES predictor_v12.teams(id),
    away_team_id bigint NOT NULL REFERENCES predictor_v12.teams(id),
    home_goals integer CHECK (home_goals >= 0),
    away_goals integer CHECK (away_goals >= 0),
    status text NOT NULL CHECK (status IN ('scheduled', 'finished', 'postponed', 'cancelled')),
    import_batch_id bigint NOT NULL,
    FOREIGN KEY (import_batch_id, competition, season)
        REFERENCES predictor_v12.import_batches(id, competition, season),
    CHECK (home_team_id <> away_team_id),
    CHECK ((home_goals IS NULL) = (away_goals IS NULL)),
    CHECK ((status = 'finished' AND home_goals IS NOT NULL)
        OR (status <> 'finished' AND home_goals IS NULL)),
    UNIQUE (source, competition, season, source_match_id),
    UNIQUE (competition, season, home_team_id, away_team_id)
);
CREATE INDEX matches_season_date ON predictor_v12.matches(season, match_date);

CREATE TABLE predictor_v12.player_season_stats (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    competition text NOT NULL CHECK (competition = 'BRA-Serie A'),
    season integer NOT NULL CHECK (season BETWEEN 2022 AND 2026),
    player_id bigint NOT NULL REFERENCES predictor_v12.players(id),
    team_id bigint NOT NULL REFERENCES predictor_v12.teams(id),
    metrics jsonb NOT NULL CHECK (jsonb_typeof(metrics) = 'object'),
    provenance jsonb NOT NULL CHECK (jsonb_typeof(provenance) = 'object'),
    import_batch_id bigint NOT NULL,
    FOREIGN KEY (import_batch_id, competition, season)
        REFERENCES predictor_v12.import_batches(id, competition, season),
    UNIQUE (competition, season, player_id, team_id)
);

INSERT INTO predictor_v12.schema_migrations(version) VALUES (1);
COMMIT;

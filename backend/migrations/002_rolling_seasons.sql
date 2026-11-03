-- Aplicar somente depois de 001, revisao e backup; nao altera public.matches.
BEGIN;
DO $$
DECLARE constraint_row record;
BEGIN
    -- Remover apenas checks de intervalo de season gerados pela migracao inicial.
    FOR constraint_row IN
        SELECT conrelid::regclass AS relation, conname
        FROM pg_constraint
        WHERE connamespace = 'predictor_v12'::regnamespace AND contype = 'c'
          AND conrelid IN ('predictor_v12.import_batches'::regclass,
                          'predictor_v12.matches'::regclass,
                          'predictor_v12.player_season_stats'::regclass)
          AND conname IN ('import_batches_season_check', 'matches_season_check', 'player_season_stats_season_check')
    LOOP
        EXECUTE format('ALTER TABLE %s DROP CONSTRAINT %I', constraint_row.relation, constraint_row.conname);
    END LOOP;
END $$;
-- Retencao historica nao usa CHECK dependente da data: janela ativa e validada na aplicacao.
ALTER TABLE predictor_v12.import_batches ADD CONSTRAINT import_batches_season_check CHECK (season BETWEEN 1900 AND 9999);
ALTER TABLE predictor_v12.matches ADD CONSTRAINT matches_season_check CHECK (season BETWEEN 1900 AND 9999);
ALTER TABLE predictor_v12.player_season_stats ADD CONSTRAINT player_season_stats_season_check CHECK (season BETWEEN 1900 AND 9999);
ALTER TABLE predictor_v12.import_batches ADD COLUMN rules_version text NOT NULL DEFAULT 'legacy-1';
ALTER TABLE predictor_v12.import_batches ALTER COLUMN rules_version DROP DEFAULT;
CREATE INDEX batches_latest_source_season ON predictor_v12.import_batches(competition, season, source, id DESC);
INSERT INTO predictor_v12.schema_migrations(version) VALUES (2);
COMMIT;

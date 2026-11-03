# Contrato de dados proposto

Modelo interno planejado, não schema definitivo nem lista garantida de campos de uma fonte.

## Partida
match_id interno estável; source_match_id; competition; season; round; home_team_id; away_team_id; scheduled_at; played_at; date_precision; status; home_goals; away_goals; source_url; fetched_at; source_hash; available_at.

## Regras
- IDs de clubes distintos e vínculos históricos preservados.
- Gols inteiros não negativos somente como resultado quando houver confirmação.
- Status planejados: scheduled, postponed, finished, unknown.
- Horário e timezone não devem ser inventados.
- Ausência não equivale a zero.
- available_at desconhecido exige política conservadora documentada.
- Adiamentos impedem usar somente o número da rodada como ordem temporal.

## Jogadores opcionais
player_id, team_id, match_id, stat_name, stat_value, unit, aggregation_scope, available_at e source_url. Minutos somente se verificados. Distinguir acumulados, eventos da partida e pontuação de fantasy.

## Previsão
prediction_id, match_id, generated_at, data_cutoff, model_version, dataset_version, feature_version, p_home, p_draw e p_away. Probabilidades finitas em [0,1], soma com tolerância 1e-6. Preservar versões anteriores.

## Features candidatas
Gols feitos e sofridos e desempenho casa/fora em janelas anteriores. Definir política para início de temporada, promovidos e dados ausentes. Features e preprocessamento ajustados apenas sobre treino.

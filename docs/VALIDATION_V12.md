# Validacao v1.2 e janela na interface

A interface consulta /scope a cada atualizacao. A opcao Atual acompanha a virada do ano; uma temporada escolhida sai da selecao quando deixa a janela ativa. Os cinco anos sao oferecidos sem constantes de calendario. Continua consultando /matches e importando CSV na base legada; isso NAO liga a aplicacao ao schema novo.

## PostgreSQL isolado
Seis testes preparados em backend/tests/test_import_v12_postgres.py: reimportacao/homonimos, correcao e retorno a arquivo anterior, mescla de metricas/proveniencia, rollback de conflito de confronto, preservacao de resultado encerrado e virada de ano com retencao de historico. Dados sao sinteticos.

Exigem TEST_DATABASE_URL para um banco descartavel vazio cujo nome termine em _test e sem schema predictor_v12. Nunca apontar para banco de trabalho. Cada teste aplica as migracoes 001 e 002 dentro de uma transacao externa e termina com ROLLBACK. O importador usa savepoints nessa transacao; nao se usa DROP SCHEMA nem se apaga banco.

Com dependencias backend instaladas e PYTHONPATH=backend:
```text
python -m pytest backend/tests/test_import_v12_postgres.py -q -rs
```
Sem TEST_DATABASE_URL, testes sao pulados, nao aprovados. No ambiente do assistente, apenas sintaxe, remocao dos delimitadores de transacao e coleta/skip desses seis testes foram verificados; para a coleta isolada foram usados modulos stub, sem executar importacao. PostgreSQL e build Next.js NAO foram executados pelo assistente.

## GitHub Actions
Workflow v12-validation.yml executa em push da feature, PR para homologacao ou disparo manual quando disponivel no GitHub. Usa PostgreSQL 16 descartavel e build Node 22. Pode consumir quota de Actions e depende de Actions estar habilitado. Credencial definida e exclusiva do servico efemero de teste, nao do banco local. O job Python cobre os cinco arquivos listados no workflow, nao a suite backend completa. O job frontend instala dependencias sem lockfile existente; reprodutibilidade ainda limitada.

A publicacao desse workflow nao comprova que passou. Verificar o resultado dos dois jobs antes de homologar. Nao houve acesso ao PostgreSQL local.

## Bloqueios reais restantes
Adaptadores dos CSVs reais com IDs preservados, integracao do coletor/API/consultas ao novo schema, consolidacao validada dos jogadores, carga em lotes e resumo operacional, reutilizacao de historico validado e alinhamento das ferramentas de avaliacao. O contrato JSON normalizado nao comprova compatibilidade com os arquivos locais. Nao marcar a feature concluida apenas porque estes testes ou build passarem.

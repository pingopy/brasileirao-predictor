# Janela movel de temporadas

## Regra aprovada
Quatro temporadas anteriores mais a atual. Esta regra substitui o intervalo fixo 2022-2026 descrito na fundacao em PROJECT_CONTEXT.md, para o novo fluxo. Em 2026: 2022-2026. Em 2027: 2023-2027. O ano e calculado em America/Sao_Paulo em cada chamada a get_seasons(); SEASONS e somente um snapshot de compatibilidade, nao deve ser usado por novos ciclos.

## Implementado nesta etapa
- Escopo dinamico, validacao e caminhos com ano de referencia injetavel para testes.
- Inicializador calcula a janela por execucao, preserva pastas antigas e aceita avancar manifestos validos do mesmo formato e competicao. Recusa retrocesso e configuracoes conflitantes.
- Simulacao nao altera manifesto nem cria pastas. --apply cria pastas e substitui o manifesto; executar sem concorrencia.
- Nenhum dado e apagado, baixado ou importado por este inicializador.

## Verificacao
21 testes de escopo e workspace passaram em ambiente Python temporario com os arquivos desta alteracao. Nao foi executada a suite completa do checkout, Docker, consultas externas ou PostgreSQL. A disponibilidade de tzdata deve ser verificada no ambiente de implantacao.

## Pendente na mesma feature
Integrar a janela ao coletor, importador unificado, API, consultas e treinamento. O coletor legado continua com seus anos fixos e o downloader local ainda nao implementa a politica abaixo. A migracao SQL isolada tambem precisa ser revisada e validada; este commit nao aplica nem modifica schema.

A temporada atual deve consultar a fonte em cada ciclo de carga, sem reaproveitar cache obsoleto. O historico validado deve ser reutilizado e permitir correcao explicita. Virada de ano nao comprova encerramento: temporada anterior com pendencias continua recebendo atualizacoes. Dados individuais exigem identidade verificavel. Importacao deve inserir e atualizar sem duplicatas, com proveniencia e resumo. Temporadas fora da janela devem ficar fora das consultas e treinamento padrao sem exclusao automatica. Nenhum desses comportamentos de integracao e declarado concluido nesta etapa.

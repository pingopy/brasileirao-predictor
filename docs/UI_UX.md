# Revisao UI/UX

Somente frontend, na branch feature/previsao-placares. Nao altera modelo, endpoints, dados ou coletor.
Tema escuro responsivo, navegacao ativa, foco visivel e link para pular ao conteudo. Dashboard separa proximos jogos, resultados e pendencias antigas. Placares mostram uma previsao principal; alternativas e informacoes tecnicas ficam recolhidas. Simulacao por intervalo ou confronto selecionado pelo nome, sem digitar ID. Corte personalizado fica em avancadas com indicador ativo. Metricas mostram a amostra avaliada, nao desempenho geral.
Consultas independentes com limite de espera, erro, nova tentativa e indicacao de dados antigos. Oito jogos por vez, com Mostrar mais. Importacao CSV preservada e explicitamente identificada como escrita no banco local.
Cinco testes Node de apresentacao passaram em ambiente temporario. Build Next.js, navegacao, responsividade e acessibilidade nao foram testados pelo assistente. Nao houve teste visual automatizado. Validar localmente depois de publicar:
```powershell
docker compose build web
if ($LASTEXITCODE -ne 0) { throw "Falha na imagem" }
docker compose run --rm --no-deps web node --test tests/presentation.test.mjs
if ($LASTEXITCODE -ne 0) { throw "Falha nos testes" }
docker compose run --rm --no-deps web npm run build
if ($LASTEXITCODE -ne 0) { throw "Falha no build" }
docker compose up -d --no-deps --force-recreate web
```
Conferir / e /placares, celular, teclado e os dois modos. Nao usa down -v, nao recria banco/API/coletor e nao promove para homologacao.

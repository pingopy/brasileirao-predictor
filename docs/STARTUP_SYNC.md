# Atualizacao ao iniciar o projeto

O coletor existente ja consulta a fonte sem cache no primeiro ciclo, antes de dormir seis horas. Recriar somente o front nao executa esse ciclo. tools/start.ps1 passa a ser a entrada recomendada no Windows: inicia banco/API, verifica se o coletor tem coleta em andamento, preserva esse ciclo ou recria o coletor para uma nova tentativa e inicia web sem dependencias extras.

A verificacao de running usa o arquivo de estado do coletor; nao e uma trava atomica entre varias chamadas do script. Nao executar inicializacoes concorrentes. O lock do worker evita dois workers ativos no mesmo volume. Em caso de erro ao ler o estado, o script para em vez de forcar um reinicio desconhecido.

Comando habitual: .\tools\start.ps1. Usar -Build apos atualizacoes de codigo/dependencias. O script nao espera ate a importacao terminar; acompanhe a sincronizacao no painel ou docker compose logs --tail=100 collector. Sucesso do comando Docker significa processo iniciado, nao dados atualizados. Falha da fonte nao deve apagar resultados do banco. Nao repetir tentativas rapidamente se houver erro, CAPTCHA ou bloqueio.

## Alternativa sem executar arquivo PowerShell
Se a politica local impedir scripts, os comandos abaixo disparam uma tentativa, mas recriam o coletor mesmo que ele esteja trabalhando. Use apenas depois de confirmar que nao ha coleta em andamento no painel:
```powershell
docker compose up -d db api
if ($LASTEXITCODE -ne 0) { throw "Falha ao iniciar banco/API" }
docker compose up -d --no-deps --force-recreate collector
if ($LASTEXITCODE -ne 0) { throw "Falha ao iniciar coletor" }
docker compose up -d --no-deps web
```
Adicionar --build ao up quando for necessario reconstruir imagens. Nenhum comando usa down -v ou remove o volume do banco. Coleta/importacao podem atualizar o banco local quando o usuario executar a inicializacao; esta publicacao de codigo nao executa esses comandos.

## Validacao pendente
Script PowerShell nao foi executado pelo assistente, nem foi realizada consulta externa. Testar: coletor parado inicia ciclo; coletor ocioso inicia novo ciclo; running e preservado; falha da fonte fica visivel; dados anteriores permanecem; resultados novos aparecem se publicados na fonte. Esta alteracao nao muda os anos fixos do coletor desta base nem corrige dados ausentes na origem. Logs sao necessarios para identificar a causa concreta dos resultados de ontem ausentes.

# Correcao: atualizacao e placar no dashboard

O dashboard anterior consultava /matches e renderizava apenas 1X2. Agora consulta tambem GET /predictions/dashboard e associa os placares por ID. Placar e principal; chances de vitoria/empate continuam em detalhes. Erros de carregamento nao sao apresentados como placares zero nem historico insuficiente.

O novo endpoint combina previsoes futuras com previas separadas dos jogos de hoje, sem resultado e sem status explicito de cancelamento/adiamento. Hoje e identificado como previa, sem confirmacao de inicio/encerramento, nunca como previsao pre-jogo comprovada. Historico exclui todo o dia atual. /predictions/scores e a pagina de proximos placares mantem a regra conservadora anterior; a simulacao manual permanece disponivel para jogos de hoje. Nenhum dado simulado e gravado. A formula do modelo nao muda.

Se houver jogos passados sem resultado, o dashboard alerta que a base pode estar desatualizada, mesmo quando um ciclo de coleta terminou. Pendencia nao comprova encerramento oficial.

O worker passa a usar headless=False no Xvfb, como configurado no downloader local, mantendo no_cache=True e recusando SDK sem esse parametro. Nao usa cookies, proxies, stealth ou contorno de bloqueios. Arquivo anterior so e substituido depois da importacao bem-sucedida. Fases fetch/import e HTTP de falha ficam no status. Logs SOURCE_SUMMARY informam linhas e placares nao vazios devolvidos pela fonte; isso nao prova completude nem origem temporal dos dados.

## Validacao
Seis testes focados passaram em Python temporario: tres de previas e tres de coletor com subprocesso/API simulados. Sintaxe do programa filho do coletor verificada. Dois testes HTTP adicionais foram preparados, nao executados pelo assistente. Sem coleta externa, build Next.js, suite completa ou PostgreSQL executados nesta revisao. O modelo foi reproduzido com a mesma formula para os testes focados; o modelo do repositorio nao e alterado. A causa concreta da base local desatualizada ainda depende dos logs do usuario; nao declarar atualizacao real concluida.

Apos aprovacao/publicacao, atualizar a branch e validar build e suite com checkout completo, como nos comandos anteriores. Para aplicar API e coletor novos, usar tools/start.ps1 -Build; se houver coleta em andamento, o script a preserva. Nao repetir tentativas diante de bloqueio. Consultar docker compose logs --tail=120 collector e conferir SOURCE_SUMMARY, fase e importacao. Esta publicacao nao executa a coleta, nao aplica migracoes nem promove branches.

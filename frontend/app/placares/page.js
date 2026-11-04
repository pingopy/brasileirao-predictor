'use client';
import {useEffect,useRef,useState} from 'react';
import {useResource,apiRequest,Notice,Empty,Stat,ScoreCard} from '../ui';
import {day,percent,validRange,fixturesInRange} from '../../lib/presentation.mjs';
export default function Scores(){
  const options=useResource('/api/predictions/options');
  const [season,setSeason]=useState(null),[mode,setMode]=useState('automatic');
  const [draft,setDraft]=useState({start:'1',end:'38'}),[applied,setApplied]=useState({start:1,end:38});
  const [asOf,setAsOf]=useState(''),[matchId,setMatchId]=useState(''),[manual,setManual]=useState(null);
  const [busy,setBusy]=useState(false),[error,setError]=useState(''),[visible,setVisible]=useState(8);
  const current=useRef(null),valid=validRange(draft.start,draft.end),today=new Date().toISOString().slice(0,10);
  useEffect(()=>{if(options.data&&season===null)setSeason(options.data.default_season);},[options.data,season]);
  const automatic=useResource(mode==='automatic'&&season!==null?`/api/predictions/scores?season=${season}&round_start=${applied.start}&round_end=${applied.end}`:null,30000);
  const fixtures=useResource(mode==='manual'&&season!==null?`/api/matches?season=${season}&limit=500&include_predictions=false`:null);
  const choices=valid?fixturesInRange(fixtures.data?.matches||[],draft.start,draft.end):[];
  useEffect(()=>{current.current?.abort();current.current=null;setManual(null);setBusy(false);setError('');setVisible(8);return()=>{current.current?.abort();current.current=null;};},[season,draft.start,draft.end,mode,asOf,matchId]);
  const report=mode==='automatic'?automatic.data:manual;
  const changed=Number(draft.start)!==applied.start||Number(draft.end)!==applied.end;
  function chooseMode(value){setMode(value);if(valid)setApplied({start:Number(draft.start),end:Number(draft.end)});}
  async function submit(event){
    event.preventDefault();if(!valid||season===null||busy)return;
    if(mode==='automatic'){setApplied({start:Number(draft.start),end:Number(draft.end)});setVisible(8);automatic.reload();return;}
    current.current?.abort();const controller=new AbortController();current.current=controller;
    setBusy(true);setError('');setManual(null);setVisible(8);
    try{const result=await apiRequest('/api/simulations/scores',{method:'POST',headers:{'Content-Type':'application/json'},signal:controller.signal,body:JSON.stringify({season,round_start:Number(draft.start),round_end:Number(draft.end),as_of:asOf||null,match_id:matchId||null})});if(current.current===controller)setManual(result);}
    catch(failure){if(current.current===controller&&failure.name!=='AbortError')setError(failure.message);}
    finally{if(current.current===controller)setBusy(false);}
  }
  return <main className="page" id="main-content">
    <header className="hero"><div><span className="eyebrow">Placares experimentais</span><h1>{mode==='automatic'?'Os próximos placares, em um só lugar':'Teste as previsões do modelo'}</h1><p>{mode==='automatic'?'Escolha as rodadas e veja o placar mais provável de cada confronto.':'Simule jogos passados ou futuros. Nos passados, compare a previsão com o resultado cadastrado.'}</p></div><span className="badge warn">Estimativas, não garantias</span></header>
    <div className="mode-grid" role="group" aria-label="Escolher modo">{[['automatic','Próximos jogos','Previsões que se atualizam automaticamente.'],['manual','Testar previsões','Execute uma simulação quando quiser.']].map(([value,title,text])=><button type="button" key={value} className={`mode-card ${mode===value?'active':''}`} aria-pressed={mode===value} onClick={()=>chooseMode(value)}><strong>{title}</strong><span>{text}</span></button>)}</div>
    {options.error&&<Notice onRetry={options.reload}>{options.error}</Notice>}
    <section className="panel" aria-label="Filtros de placares"><form onSubmit={submit}><div className="filters">
      <label className="field">Temporada<select disabled={!options.data} value={season??''} onChange={event=>{setSeason(Number(event.target.value));setMatchId('');if(valid)setApplied({start:Number(draft.start),end:Number(draft.end)});}}>{!options.data&&<option value="">Carregando…</option>}{options.data?.seasons.slice().reverse().map(year=><option key={year} value={year}>{year}</option>)}</select></label>
      <label className="field">Da rodada<input type="number" min="1" max="38" step="1" required value={draft.start} onChange={event=>{setDraft({...draft,start:event.target.value});setMatchId('');}}/></label>
      <label className="field">Até a rodada<input type="number" min="1" max="38" step="1" required value={draft.end} onChange={event=>{setDraft({...draft,end:event.target.value});setMatchId('');}}/></label>
      <button className="button" disabled={!valid||season===null||busy||(mode==='manual'&&asOf>today)}>{mode==='automatic'?'Aplicar filtro':busy?'Simulando…':matchId?'Simular este jogo':'Simular intervalo'}</button>
      {mode==='manual'&&<label className="field wide-field">Quais jogos você quer testar?<select value={matchId} disabled={fixtures.loading||!valid} onChange={event=>setMatchId(event.target.value)}><option value="">Todos os jogos do intervalo</option>{choices.map(row=><option key={row.id} value={row.id}>{day(row.date)} · {row.home} × {row.away} · Rodada {row.round}</option>)}</select><small>Escolha um confronto pelo nome ou mantenha o intervalo completo.</small></label>}
    </div>
    {mode==='manual'&&<details className="advanced"><summary>Opções avançadas{asOf?' — corte personalizado ativo':''}</summary><p>Normalmente, cada jogo usa apenas resultados anteriores à sua data. Use este campo só para testar um corte ainda mais antigo.</p><label className="field">Considerar resultados anteriores a<input type="date" max={today} value={asOf} onChange={event=>setAsOf(event.target.value)}/></label><small>O dia escolhido fica de fora do histórico. Referência de datas: UTC.</small></details>}
    </form>
      {!valid&&<p className="filter-hint" role="alert">Escolha rodadas inteiras de 1 a 38, sem inverter o início e o fim.</p>}
      {mode==='automatic'&&changed&&<p className="filter-hint">Você alterou as rodadas. Clique em Aplicar filtro para atualizar a seleção.</p>}
      {mode==='manual'&&asOf>today&&<p className="filter-hint" role="alert">O corte não pode ser uma data futura.</p>}
      {mode==='manual'&&asOf&&<div className="filter-pill">Corte personalizado: {day(asOf)} <button type="button" className="button small secondary" onClick={()=>setAsOf('')}>Usar padrão</button></div>}
      <p className="filter-hint">{mode==='automatic'?'Atualiza a cada 30 segundos sem disparar coleta. Jogos de hoje não entram por segurança.':'A simulação só começa ao clicar. Nenhum resultado real será alterado.'}</p>
      {mode==='manual'&&fixtures.error&&<Notice kind="info" onRetry={fixtures.reload}>Não foi possível carregar a lista de confrontos. Você ainda pode tentar simular o intervalo completo.</Notice>}
    </section>
    {(error||(mode==='automatic'&&automatic.error))&&<Notice onRetry={mode==='automatic'?automatic.reload:undefined}>{error||automatic.error}{report&&<p>Os dados exibidos são da última consulta disponível.</p>}</Notice>}
    {mode==='automatic'&&automatic.loading&&<div className="loading" role="status">Calculando os próximos placares…</div>}
    {mode==='manual'&&!report&&!busy&&!error&&<div className="section"><Empty title="Sua simulação começa aqui">Escolha a temporada e as rodadas. Depois, clique em Simular intervalo ou selecione um confronto.</Empty></div>}
    {busy&&<div className="loading" role="status">Simulando com o histórico anterior a cada jogo…</div>}
    {report&&<section className="section"><div className="section-head"><div><h2>{mode==='automatic'?'Placares dos próximos jogos':'Resultado da simulação'}</h2><p role="status">{report.results.length} jogos selecionados · Rodadas {report.round_start} a {report.round_end} · Temporada {report.season}</p></div><span className="badge subtle">{mode==='automatic'?'Atualização automática':'Simulação manual'}</span></div>
      {mode==='manual'&&<><div className="stats-grid"><Stat label="Jogos passados avaliados" value={report.metrics.evaluated_past_games}/><Stat label="Acerto do placar principal" value={percent(report.metrics.exact_score_accuracy)}/><Stat label="Resultado entre as 3 opções" value={percent(report.metrics.top3_score_accuracy)}/></div><p className="metrics-note">Amostra: {report.metrics.evaluated_past_games} jogos com previsão e resultado comparável. Isso não mede o desempenho geral do modelo.{report.metrics.mean_absolute_goals_error!=null&&` Erro médio de gols por equipe: ${report.metrics.mean_absolute_goals_error.toFixed(2)}.`}</p></>}
      {!report.results.length?<Empty title="Nenhum jogo neste intervalo">Confira a temporada e as rodadas. No modo automático, só entram partidas cadastradas após o dia atual e sem placar.</Empty>:<><div className="cards-grid section">{report.results.slice(0,visible).map(row=><ScoreCard key={row.id} row={row} model={report.model_version}/>)}</div><div className="load-more"><small>Mostrando {Math.min(visible,report.results.length)} de {report.results.length}</small>{visible<report.results.length&&<button type="button" className="button secondary" onClick={()=>setVisible(n=>n+8)}>Mostrar mais jogos</button>}</div></>}
      <details className="advanced"><summary>Limites e informações técnicas</summary><p>{report.warning}</p><p>Modelo: {report.model_version}. Corte solicitado: {day(report.as_of_exclusive_utc)}. Os resultados retrospectivos usam a base atual, não uma versão comprovadamente disponível na época.</p></details>
    </section>}
  </main>;
}

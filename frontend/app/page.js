'use client';
import Link from 'next/link';
import {useEffect,useState} from 'react';
import {useResource,apiRequest,Notice,Empty,Stat,ScoreCard} from './ui';
import {classifyMatches,day,moment,filterGames,validateGameFilters} from '../lib/presentation.mjs';

const EMPTY_FILTERS={dateFrom:'',dateTo:'',roundFrom:'',roundTo:''};
export default function Dashboard(){
  const options=useResource('/api/predictions/options');
  const [season,setSeason]=useState(null),[view,setView]=useState('upcoming'),[visible,setVisible]=useState(8);
  const [draft,setDraft]=useState(EMPTY_FILTERS),[applied,setApplied]=useState(EMPTY_FILTERS),[filterError,setFilterError]=useState('');
  const [file,setFile]=useState(null),[busy,setBusy]=useState(false),[uploadError,setUploadError]=useState(''),[message,setMessage]=useState('');
  useEffect(()=>{if(options.data&&season===null)setSeason(options.data.default_season);},[options.data,season]);
  const games=useResource(season===null?null:`/api/matches?season=${season}`,30000);
  const forecasts=useResource(season===null||view!=='upcoming'?null:`/api/predictions/dashboard?season=${season}`,30000);
  const byId=new Map((forecasts.data?.results||[]).map(row=>[String(row.id),row]));
  const sync=useResource('/api/sync',30000);
  useEffect(()=>setVisible(8),[season,view,applied]);
  const allRows=games.data?.matches||[],rows=filterGames(allRows,applied);
  const today=new Date().toISOString().slice(0,10),groups=classifyMatches(rows,today);
  const pendingTotal=classifyMatches(allRows,today).pending.length;
  const labels={upcoming:'Próximos jogos',finished:'Resultados',pending:'Pendências da base'};
  const syncLabels={waiting:'Aguardando sincronização',running:'Atualizando a base',success:'Último ciclo concluído',failed:'Falha na sincronização',blocked:'Coleta pausada — revisão necessária',unavailable:'Coletor indisponível'};
  const syncLabel=sync.loading?'Consultando status':sync.error?'Coletor indisponível':syncLabels[sync.data?.status]||'Status não informado';
  const selected=groups[view],changed=Object.keys(EMPTY_FILTERS).some(key=>draft[key]!==applied[key]);
  function clearFilters(){setDraft(EMPTY_FILTERS);setApplied(EMPTY_FILTERS);setFilterError('');}
  function applyFilters(event){event.preventDefault();try{setApplied(validateGameFilters(draft));setFilterError('');}catch(error){setFilterError(error.message);}}
  async function upload(event){
    event.preventDefault();if(!file||busy)return;
    if(file.size>5000000){setUploadError('Escolha um calendário CSV de até 5 MB.');return;}
    const form=event.currentTarget;setBusy(true);setUploadError('');setMessage('');
    try{const body=new FormData();body.append('file',file);const result=await apiRequest('/api/imports/schedule',{method:'POST',body});setMessage(`Calendário processado: ${result.imported} registros.`);setFile(null);form.reset();games.reload();forecasts.reload();sync.reload();}
    catch(error){setUploadError(error.message);}finally{setBusy(false);}
  }
  return <main className="page" id="main-content">
    <header className="hero"><div><span className="eyebrow">Acompanhamento da temporada</span><h1>Visão geral</h1><p>Placares previstos, resultados e chances de vitória ou empate.</p></div><div className="hero-actions"><Link className="button" href="/placares">Ver placares e simulações →</Link></div></header>
    <section className="panel status-line" aria-label="Sincronização da base"><div className="status-copy"><span className={`badge ${sync.data?.status==='success'&&!sync.error?'good':'subtle'}`}>{syncLabel}</span><p>{sync.data?.last_success?`Última sincronização concluída: ${moment(sync.data.last_success)}`:'Sem sincronização confirmada.'}</p></div><button type="button" className="button small secondary" onClick={sync.reload}>Consultar status</button></section>
    {(sync.error||sync.data?.error)&&<Notice kind="info" onRetry={sync.reload}>{sync.error?'Status do coletor indisponível; os jogos cadastrados continuam consultáveis.':sync.data.error}</Notice>}
    {options.error&&<Notice onRetry={options.reload}>{options.error}</Notice>}
    <section className="panel section" aria-label="Filtrar por data e rodada"><div className="section-head"><div><h2>Encontre os jogos</h2><p>Combine o período das partidas com as rodadas que quer acompanhar.</p></div></div><form onSubmit={applyFilters}><div className="filters" style={{gridTemplateColumns:'repeat(auto-fit,minmax(min(100%,210px),1fr))'}}>
      <label className="field">Data inicial do jogo<input type="date" value={draft.dateFrom} onChange={event=>setDraft({...draft,dateFrom:event.target.value})}/></label>
      <label className="field">Data final do jogo<input type="date" value={draft.dateTo} onChange={event=>setDraft({...draft,dateTo:event.target.value})}/></label>
      <label className="field">Da rodada<input type="number" min="1" max="38" step="1" placeholder="Todas" value={draft.roundFrom} onChange={event=>setDraft({...draft,roundFrom:event.target.value})}/></label>
      <label className="field">Até a rodada<input type="number" min="1" max="38" step="1" placeholder="Todas" value={draft.roundTo} onChange={event=>setDraft({...draft,roundTo:event.target.value})}/></label>
      <div className="hero-actions wide-field"><button className="button">Aplicar filtros</button><button type="button" className="button secondary" onClick={clearFilters}>Limpar filtros</button></div>
    </div></form>{filterError&&<Notice>{filterError}</Notice>}{changed&&<p className="filter-hint">Há alterações ainda não aplicadas. Clique em Aplicar filtros.</p>}<p className="filter-hint">Datas dos jogos, não o corte do histórico. Os filtros se combinam e incluem os limites; campos vazios não restringem a lista. Não alteram os dados usados pelo modelo.</p>
    <p className="filter-hint">Filtro aplicado: {applied.dateFrom?day(applied.dateFrom):'qualquer data inicial'} até {applied.dateTo?day(applied.dateTo):'qualquer data final'} · Rodadas {applied.roundFrom||'1'} a {applied.roundTo||'38'}.</p></section>
    <div className="stats-grid"><Stat label="Jogos no filtro" value={games.data?rows.length:'—'} detail="Na lista carregada"/><Stat label="Com resultado" value={games.data?groups.finished.length:'—'} detail="No filtro aplicado"/><Stat label="Sem resultado" value={games.data?groups.upcoming.length+groups.pending.length:'—'} detail="No filtro aplicado"/></div>
    {games.data&&pendingTotal>0&&<Notice kind="info">Há {pendingTotal} jogos passados ou sem data ainda sem resultado na base completa carregada. Os filtros não eliminam essa pendência. Confirme a sincronização antes de interpretar as previsões.</Notice>}
    <section className="section"><div className="section-head"><div><h2>Jogos da temporada</h2><p>Placares de hoje são prévias sem confirmação de início ou encerramento.</p></div><label className="field">Temporada<select disabled={!options.data} value={season??''} onChange={event=>{setSeason(Number(event.target.value));clearFilters();}}>{!options.data&&<option value="">Carregando…</option>}{options.data?.seasons.slice().reverse().map(year=><option key={year} value={year}>{year}</option>)}</select></label></div>
      <div className="segmented" role="group" aria-label="Filtrar jogos">{Object.entries(labels).map(([key,label])=><button type="button" key={key} className={view===key?'active':''} aria-pressed={view===key} onClick={()=>setView(key)}>{label}<span>{games.data?groups[key].length:'—'}</span></button>)}</div>
      {games.error&&<Notice onRetry={games.reload}>{games.error}{games.data&&<p>Exibindo a última consulta disponível, que pode estar desatualizada.</p>}</Notice>}
      {view==='upcoming'&&forecasts.error&&<Notice onRetry={forecasts.reload}>{forecasts.error}<p>As chances de vitória/empate não substituem um placar previsto. Não vamos inventar um placar para preencher o cartão.</p></Notice>}
      {view==='pending'&&<p className="filter-hint">Jogos antigos ou sem data, ainda sem resultado na base. Não é confirmação do status oficial.</p>}
      {games.loading&&<div className="loading" role="status">Carregando os jogos…</div>}
      {!games.loading&&games.data&&!selected.length&&<div className="section"><Empty title="Nenhum jogo nesta seleção">Ajuste datas e rodadas, limpe os filtros ou confira a temporada e o status da base.</Empty></div>}
      {games.data&&selected.length>0&&<div className="cards-grid section">{selected.slice(0,visible).map(row=>view==='upcoming'?<ScoreCard key={row.id} row={{...row,...(byId.get(String(row.id))||{}),forecast_loading:forecasts.loading}} model={forecasts.data?.model_version} outcomes={row.probabilities}/>:<article className="match-card" key={row.id}><div className="card-meta"><span className="badge">Rodada {row.round??'não informada'}</span><span>{day(row.date)}</span>{row.time&&<span>{row.time}</span>}</div>
        {view==='finished'?<div className="result-line"><span>{row.home}</span><strong>{row.hg} × {row.ag}</strong><span>{row.away}</span></div>:<><h3 className="match-title">{row.home}<span>×</span>{row.away}</h3><div className="unavailable"><strong>Resultado ainda não cadastrado</strong><p>Este confronto não é tratado como uma partida futura.</p></div></>}
      </article>)}</div>}
      {games.data&&selected.length>0&&<div className="load-more"><small>Mostrando {Math.min(visible,selected.length)} de {selected.length}</small>{visible<selected.length&&<button type="button" className="button secondary" onClick={()=>setVisible(n=>n+8)}>Mostrar mais jogos</button>}</div>}
    </section>
    <details className="utilities"><summary>Gerenciar dados — importação manual</summary><p className="muted">Calendário de partidas CSV, até 5 MB. Atualiza o banco local. Não use estatísticas de jogadores.</p><form onSubmit={upload}><label className="field">Calendário CSV<input type="file" accept=".csv" onChange={event=>setFile(event.target.files?.[0]||null)}/></label><button className="button secondary" disabled={busy||!file}>{busy?'Processando…':'Importar calendário'}</button></form>{uploadError&&<Notice>{uploadError}</Notice>}{message&&<Notice kind="success">{message}</Notice>}</details>
    <p className="footer-note">Estimativas experimentais, sem garantia de resultado. A tela consulta a base a cada 30 segundos; isso não dispara uma nova coleta. Estatísticas individuais ainda não alimentam o modelo.</p>
  </main>;
}

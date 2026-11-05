'use client';
import {useCallback, useEffect, useState} from 'react';
import {day, percent} from '../lib/presentation.mjs';

export async function apiRequest(url, options={}) {
  const controller = new AbortController(); let expired=false;
  const abort = ()=>controller.abort();
  options.signal?.addEventListener('abort',abort,{once:true});
  if (options.signal?.aborted) controller.abort();
  const timer=setTimeout(()=>{expired=true;controller.abort();},12000);
  try {
    const response=await fetch(url,{...options,cache:'no-store',signal:controller.signal});
    const body=await response.json().catch(()=>null);
    if (!response.ok) throw new Error(typeof body?.detail==='string' ? body.detail : `Não foi possível concluir a solicitação (${response.status}). Confira os filtros e tente novamente.`);
    if (controller.signal.aborted) throw new DOMException('Solicitação cancelada','AbortError');
    if (!body) throw new Error('A aplicação retornou uma resposta inválida. Tente atualizar.');
    return body;
  } catch (error) {
    if (options.signal?.aborted) throw new DOMException('Solicitação cancelada','AbortError');
    if (expired) throw new Error('A solicitação demorou mais que o esperado. Tente novamente.');
    if (error.name==='TypeError') throw new Error('Não foi possível conectar à aplicação. Verifique os serviços.');
    throw error;
  } finally {
    clearTimeout(timer); options.signal?.removeEventListener('abort',abort);
  }
}
export function useResource(url, interval=0) {
  const [state,setState]=useState({data:null,error:'',loading:!!url,refreshing:false});
  const [revision,setRevision]=useState(0);
  const reload=useCallback(()=>setRevision(n=>n+1),[]);
  useEffect(()=>{
    if (!url) {setState({data:null,error:'',loading:false,refreshing:false});return;}
    let active=true,running=false,controller;
    setState({data:null,error:'',loading:true,refreshing:false});
    async function load() {
      if (running) return;
      running=true;controller=new AbortController();
      setState(s=>({...s,refreshing:true}));
      try {
        const data=await apiRequest(url,{signal:controller.signal});
        if (active) setState({data,error:'',loading:false,refreshing:false});
      } catch(error) {
        if (active && error.name!=='AbortError') setState(s=>({...s,error:error.message,loading:false,refreshing:false}));
      } finally {running=false;}
    }
    load();const timer=interval ? setInterval(load,interval) : null;
    return ()=>{active=false;controller?.abort();if(timer)clearInterval(timer);};
  },[url,interval,revision]);
  return {...state,reload};
}
export function Notice({children,onRetry,kind='error'}) {
  return <div className={`notice ${kind}`} role={kind==='error'?'alert':'status'}><div>{children}</div>{onRetry&&<button type="button" className="button small secondary" onClick={onRetry}>Tentar novamente</button>}</div>;
}
export function Empty({title,children}) {return <div className="empty"><span className="empty-mark" aria-hidden="true">○</span><h3>{title}</h3><p>{children}</p></div>;}
export function Stat({label,value,detail}) {return <div className="stat"><span>{label}</span><strong>{value}</strong>{detail&&<small>{detail}</small>}</div>;}
export function ScoreCard({row,model,outcomes}) {
  const prediction=row.prediction,best=prediction?.top_scores?.[0];
  return <article className="match-card">
    <div className="card-meta"><span className="badge">Rodada {row.round}</span><span>{day(row.date)}</span>{row.time&&<span>{row.time} · horário da base</span>}{row.day_preview&&<span className="badge warn">Prévia de hoje · início não verificado</span>}{row.retrospective&&<span className="badge subtle">Retrospectiva</span>}</div>
    <h3 className="match-title">{row.home}<span aria-label="contra">×</span>{row.away}</h3>
    {best ? <>
      <div className="score-comparison"><div className="score-panel forecast"><span>{row.day_preview?'Prévia de placar':'Placar previsto'}</span><strong>{best.home_goals}<i>×</i>{best.away_goals}</strong><small>{percent(best.probability)} de probabilidade deste placar</small></div>
        {row.actual_score&&<div className="score-panel actual"><span>Resultado na base</span><strong>{row.actual_score[0]}<i>×</i>{row.actual_score[1]}</strong><small>Usado apenas na comparação</small></div>}
      </div>
      <details className="card-details"><summary>Ver outras possibilidades</summary><div className="alternatives">{prediction.top_scores.slice(1).map(s=><div key={`${s.home_goals}-${s.away_goals}`}><strong>{s.home_goals} × {s.away_goals}</strong><span>{percent(s.probability)}</span></div>)}</div><small>Cada percentual se refere a um placar específico. As opções não somam 100%.</small></details>
    </> : <div className="unavailable"><strong>{row.forecast_loading?'Calculando placar…':row.reason?'Histórico insuficiente':'Placar indisponível'}</strong><p>{row.forecast_loading?'Aguardando o cálculo do placar.':row.reason||'Não há placar disponível nesta consulta; confira o status acima.'}</p></div>}
    {outcomes&&<details className="card-details"><summary>Chances de vitória e empate</summary><div className="probabilities">{[['home','Mandante'],['draw','Empate'],['away','Visitante']].map(([key,label])=><div key={key}><span>{label}</span><strong>{percent(outcomes[key])}</strong></div>)}</div></details>}
    {row.cutoff_date_exclusive_utc&&<details className="technical"><summary>Detalhes do cálculo</summary><p>Histórico: {row.history_rows} jogos · Resultados anteriores a {day(row.cutoff_date_exclusive_utc)} (UTC).</p><p>Modelo: {model}</p>{prediction&&<p>Gols esperados: {prediction.expected_goals.home.toFixed(2)} × {prediction.expected_goals.away.toFixed(2)}</p>}</details>}
  </article>;
}

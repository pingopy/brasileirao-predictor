'use client';
import { useEffect, useRef, useState } from 'react';
const percent = n => n == null ? '—' : new Intl.NumberFormat('pt-BR', {style:'percent', maximumFractionDigits:1}).format(n);
async function request(url, options = {}) {
  const response = await fetch(url, {...options, cache:'no-store'});
  const body = await response.json();
  if (!response.ok) throw new Error(typeof body.detail === 'string' ? body.detail : JSON.stringify(body.detail));
  return body;
}
export default function Scores() {
  const [options, setOptions] = useState(null), [season, setSeason] = useState(null);
  const [mode, setMode] = useState('automatic'), [start, setStart] = useState('1'), [end, setEnd] = useState('38');
  const [asOf, setAsOf] = useState(''), [matchId, setMatchId] = useState('');
  const [automatic, setAutomatic] = useState(null), [manual, setManual] = useState(null);
  const [error, setError] = useState(''), [busy, setBusy] = useState(false);
  const manualRequest = useRef(null);
  const valid = season !== null && Number.isInteger(Number(start)) && Number.isInteger(Number(end)) && Number(start) >= 1 && Number(end) <= 38 && Number(start) <= Number(end);
  useEffect(() => {
    const controller = new AbortController();
    request('/api/predictions/options', {signal:controller.signal}).then(value => {
      setOptions(value); setSeason(value.default_season);
    }).catch(e => { if (e.name !== 'AbortError') setError(e.message); });
    return () => controller.abort();
  }, []);
  useEffect(() => {
    manualRequest.current?.abort(); setManual(null); setBusy(false); setError('');
    return () => manualRequest.current?.abort();
  }, [season, start, end, asOf, matchId, mode]);
  useEffect(() => {
    if (mode !== 'automatic' || !valid) { setAutomatic(null); return; }
    let active = true, running = false, controller;
    async function refresh() {
      if (running) return;
      running = true; controller = new AbortController();
      try {
        const value = await request(`/api/predictions/scores?season=${season}&round_start=${start}&round_end=${end}`, {signal:controller.signal});
        if (active) { setAutomatic(value); setError(''); }
      } catch (e) { if (active && e.name !== 'AbortError') { setAutomatic(null); setError(e.message); } }
      finally { running = false; }
    }
    setAutomatic(null); refresh();
    const timer = setInterval(refresh, 30000);
    return () => { active = false; clearInterval(timer); controller?.abort(); };
  }, [season, start, end, mode, valid]);
  async function simulate(event) {
    event.preventDefault(); if (!valid || busy) return;
    manualRequest.current?.abort();
    const controller = new AbortController(); manualRequest.current = controller;
    setBusy(true); setManual(null); setError('');
    try {
      const body = {season, round_start:Number(start), round_end:Number(end), as_of:asOf || null, match_id:matchId.trim() || null};
      const value = await request('/api/simulations/scores', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(body), signal:controller.signal});
      if (manualRequest.current === controller) setManual(value);
    } catch (e) { if (manualRequest.current === controller && e.name !== 'AbortError') setError(e.message); }
    finally { if (manualRequest.current === controller) setBusy(false); }
  }
  const report = mode === 'automatic' ? automatic : manual;
  return <main style={{maxWidth:1000, margin:'auto', padding:24}}>
    <h1>Previsao de placares</h1>
    <p>Modelo experimental: placares provaveis, nao resultados garantidos.</p>
    <button onClick={()=>setMode('automatic')} aria-pressed={mode==='automatic'}>Automatico — futuros</button>{' '}
    <button onClick={()=>setMode('manual')} aria-pressed={mode==='manual'}>Simulacao manual — passados e futuros</button>
    <form onSubmit={simulate} style={{display:'grid',gap:12,marginTop:16}}>
      <label>Temporada <select disabled={!options} value={season ?? ''} onChange={e=>setSeason(Number(e.target.value))}>
        {!options && <option value="">Carregando</option>}
        {options?.seasons.slice().reverse().map(year=><option key={year} value={year}>{year}</option>)}
      </select></label>
      <label>Rodada inicial <input type="number" min="1" max="38" step="1" required value={start} onChange={e=>setStart(e.target.value)}/></label>
      <label>Rodada final <input type="number" min="1" max="38" step="1" required value={end} onChange={e=>setEnd(e.target.value)}/></label>
      {mode === 'manual' && <>
        <label>Corte do historico, exclusivo (vazio = hoje UTC) <input type="date" value={asOf} onChange={e=>setAsOf(e.target.value)}/></label>
        <label>ID de um jogo, opcional <input maxLength={128} value={matchId} onChange={e=>setMatchId(e.target.value)} placeholder="Vazio: todo o intervalo"/></label>
        <button disabled={!valid || busy}>{busy ? 'Simulando...' : 'Simular agora'}</button>
      </>}
    </form>
    {!valid && options && <p role="alert">Escolha um intervalo inteiro entre as rodadas 1 e 38, sem inverter inicio e fim.</p>}
    {mode === 'automatic' ? <p>Atualiza ao abrir, trocar filtros e a cada 30 segundos. Nao dispara coleta. Jogos de hoje sao excluidos por falta de horario confiavel.</p>
      : <p>Executa somente ao clicar. Usa resultados anteriores ao corte e ao dia de cada jogo. Nao grava nem alimenta o modelo com placares simulados.</p>}
    {error && <p role="alert">{error}</p>}
    {mode === 'automatic' && valid && !report && !error && <p>Calculando...</p>}
    {report && <section aria-live="polite">
      <p>{report.model_version} · {report.results.length} jogos · corte solicitado: {report.as_of_exclusive_utc}</p>
      <p>{report.warning}</p>
      {report.metrics.evaluated_past_games > 0 && <p>Jogos passados avaliados: {report.metrics.evaluated_past_games} · Acerto exato: {percent(report.metrics.exact_score_accuracy)} · Top 3: {percent(report.metrics.top3_score_accuracy)} · Erro medio de gols por equipe: {report.metrics.mean_absolute_goals_error.toFixed(2)}</p>}
      {!report.results.length && <p>Nenhum jogo encontrado para este modo e intervalo.</p>}
      {report.results.map(row=><article key={row.id} style={{background:'#1d293b',padding:16,marginBottom:12,borderRadius:8}}>
        <h2>{row.home} × {row.away}</h2>
        <p>Rodada {row.round} · {row.date} · ID: {row.id}</p>
        {row.prediction ? <>
          <ol>{row.prediction.top_scores.map(score=><li key={`${score.home_goals}-${score.away_goals}`}>{score.home_goals} × {score.away_goals} — {percent(score.probability)}</li>)}</ol>
          <p>Gols esperados: {row.prediction.expected_goals.home.toFixed(2)} × {row.prediction.expected_goals.away.toFixed(2)}</p>
        </> : <p>{row.reason}</p>}
        {row.actual_score && <p>Placar real: {row.actual_score[0]} × {row.actual_score[1]}</p>}
        <small>Historico: {row.history_rows} jogos · corte exclusivo: {row.cutoff_date_exclusive_utc}</small>
      </article>)}
    </section>}
  </main>;
}

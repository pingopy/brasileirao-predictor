'use client';
import { useEffect, useState } from 'react';

export default function Page() {
  const [season, setSeason] = useState(2026);
  const [data, setData] = useState(null);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const [file, setFile] = useState(null);
  const [message, setMessage] = useState('');
  async function load(year) {
    setError(''); setData(null);
    try {
      const response = await fetch(`/api/matches?season=${year}`);
      if (!response.ok) throw new Error(`Falha ao consultar API: ${response.status}`);
      setData(await response.json());
    } catch (e) { setError(e.message); }
  }
  useEffect(() => { load(season); }, [season]);
  async function upload(event) {
    event.preventDefault();
    if (!file || busy) return;
    setBusy(true); setError(''); setMessage('');
    try {
      const body = new FormData(); body.append('file', file);
      const response = await fetch('/api/imports/schedule', { method: 'POST', body });
      const result = await response.json();
      if (!response.ok) throw new Error(JSON.stringify(result.detail));
      setMessage(`${result.imported} registros importados.`);
      await load(season);
    } catch (e) { setError(e.message); }
    finally { setBusy(false); }
  }
  const upcoming = data?.matches.filter(m => m.hg === null) || [];
  const finished = data?.matches.filter(m => m.hg !== null) || [];
  const pct = p => `${(100 * p).toFixed(1)}%`;
  return <main style={{maxWidth:1000,margin:'auto',padding:24}}>
    <h1>Brasileirao Predictor</h1>
    <p>Primeiro incremento local — probabilidades experimentais, sem garantia de acerto.</p>
    <form onSubmit={upload}>
      <label>Calendario soccerdata (CSV): <input type="file" accept=".csv" onChange={e=>setFile(e.target.files[0])}/></label>
      <button disabled={busy || !file}>{busy ? 'Importando...' : 'Importar'}</button>
    </form>
    <p><label>Temporada: <select value={season} onChange={e=>setSeason(Number(e.target.value))}><option>2026</option><option>2025</option></select></label></p>
    {error && <p role="alert" style={{color:'#ffb0b0'}}>{error}</p>}
    {message && <p role="status">{message}</p>}
    {!data && !error && <p>Carregando...</p>}
    {data && <><p>{finished.length} resultados cadastrados · {upcoming.length} jogos sem resultado · {data.model_version}</p>
      <h2>Proximos confrontos / pendentes</h2>
      {!upcoming.length && <p>Sem confrontos pendentes. Importe o calendario de 2026.</p>}
      {upcoming.map(m=><article key={m.id} style={{background:'#1d293b',padding:16,marginBottom:12,borderRadius:8}}>
        <small>Rodada {m.round} · {m.date} · {m.time || 'Horario indefinido'}</small>
        <h3>{m.home} × {m.away}</h3>
        {m.probabilities ? <p>Mandante {pct(m.probabilities.home)} · Empate {pct(m.probabilities.draw)} · Visitante {pct(m.probabilities.away)}</p> : <p>Sem previsao: historico insuficiente ou partida pendente no passado.</p>}
      </article>)}
      <h2>Resultados recentes cadastrados</h2>
      {finished.slice(-20).reverse().map(m=><p key={m.id}>{m.date}: {m.home} {m.hg} × {m.ag} {m.away}</p>)}
    </>}
  </main>;
}

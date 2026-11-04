'use client';
import { useEffect, useState } from 'react';

const percent = value => new Intl.NumberFormat('pt-BR', {style:'percent', maximumFractionDigits:1}).format(value);
const day = value => value.split('-').reverse().join('/');

export default function Page() {
  const [season, setSeason] = useState(null);
  const [scope, setScope] = useState(null);
  const [data, setData] = useState(null);
  const [sync, setSync] = useState(null);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const [file, setFile] = useState(null);
  const [message, setMessage] = useState('');
  useEffect(() => {
    let active = true, running = false;
    async function refresh() {
      if (running) return;
      running = true;
      try {
        const response = await fetch('/api/scope', {cache:'no-store'});
        if (!response.ok) throw new Error('Nao foi possivel consultar as temporadas');
        const window = await response.json();
        if (!active) return;
        setScope(window);
        if (season !== null && !window.seasons.includes(season)) {
          setSeason(null);
          return;
        }
        const selected = season ?? window.current_season;
        const matches = await fetch(`/api/matches?season=${selected}`, {cache:'no-store'});
        if (!matches.ok) throw new Error(`API indisponivel: ${matches.status}`);
        const result = await matches.json();
        if (active) { setData(result); setError(''); }
      } catch (e) { if (active) setError(e.message); }
      finally { running = false; }
      try {
        const response = await fetch('/api/sync', {cache:'no-store'});
        if (!response.ok) throw new Error('Collector indisponivel');
        const result = await response.json();
        if (active) setSync(result);
      } catch { if (active) setSync({status:'unavailable'}); }
    }
    setData(null);
    refresh();
    const timer = setInterval(refresh, 30000);
    return () => { active = false; clearInterval(timer); };
  }, [season, message]);
  async function upload(event) {
    event.preventDefault();
    if (!file || busy) return;
    setBusy(true); setError('');
    try {
      const body = new FormData(); body.append('file', file);
      const response = await fetch('/api/imports/schedule', {method:'POST', body});
      const result = await response.json();
      if (!response.ok) throw new Error(JSON.stringify(result.detail));
      setMessage(`${result.imported} registros importados em ${new Date().toLocaleTimeString('pt-BR')}.`);
    } catch (e) { setError(e.message); }
    finally { setBusy(false); }
  }
  const pending = data?.matches.filter(m => m.hg === null) || [];
  const finished = data?.matches.filter(m => m.hg !== null) || [];
  const status = {waiting:'Aguardando API', running:'Buscando calendarios', success:'Ultima sincronizacao concluida', failed:'Falha na sincronizacao', unavailable:'Status do coletor indisponivel'};
  return <main style={{maxWidth:1000,margin:'auto',padding:24}}>
    <h1>Brasileirao Predictor</h1>
    <p>Probabilidades experimentais. O modelo ainda nao usa estatisticas individuais.</p>
    <section aria-live="polite">
      <p>{sync ? status[sync.status] || sync.status : 'Consultando sincronizacao...'}{sync?.current_season ? ` — ${sync.current_season}` : ''}</p>
      {sync?.last_success && <p>Ultimo ciclo completo: {new Date(sync.last_success).toLocaleString('pt-BR')}</p>}
      {sync?.error && <p role="alert">{sync.error}</p>}
      <small>A tela consulta o banco a cada 30 segundos, sem disparar coleta.</small>
    </section>
    <details><summary>Importacao manual de calendario CSV (base legada)</summary>
      <form onSubmit={upload}>
        <label>CSV: <input type="file" accept=".csv" onChange={e=>setFile(e.target.files[0])}/></label>
        <button disabled={busy || !file}>{busy ? 'Importando...' : 'Importar'}</button>
      </form>
    </details>
    <p><label>Temporada: <select disabled={!scope} value={season ?? ''} onChange={e=>setSeason(e.target.value === '' ? null : Number(e.target.value))}>
      <option value="">Atual{scope ? ` (${scope.current_season})` : ''}</option>
      {scope?.seasons.slice().reverse().map(year=><option key={year} value={year}>{year}</option>)}
    </select></label></p>
    {error && <p role="alert">{error}</p>}
    {message && <p role="status">{message}</p>}
    {!data && !error && <p>Carregando...</p>}
    {data && <><p>{finished.length} resultados · {pending.length} confrontos sem resultado · {data.model_version}</p>
      <h2>Proximos confrontos / pendentes</h2>
      {!data.matches.length && <p>Sem jogos cadastrados para esta temporada. Acompanhe o status da coleta.</p>}
      {!!data.matches.length && !pending.length && <p>Nenhum confronto pendente nesta temporada.</p>}
      {pending.map(m=><article key={m.id}>
        <small>Rodada {m.round} · {day(m.date)} · {m.time || 'Horario indefinido'}</small>
        <h3>{m.home} × {m.away}</h3>
        {m.probabilities ? <p>{m.home}: {percent(m.probabilities.home)} · Empate: {percent(m.probabilities.draw)} · {m.away}: {percent(m.probabilities.away)}</p>
          : <p>Sem previsao: historico insuficiente ou partida pendente no passado.</p>}
      </article>)}
      <h2>Resultados recentes cadastrados</h2>
      {finished.slice(-20).reverse().map(m=><p key={m.id}>{day(m.date)}: {m.home} {m.hg} × {m.ag} {m.away}</p>)}
    </>}
  </main>;
}

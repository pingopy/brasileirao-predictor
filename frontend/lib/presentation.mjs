export function percent(value) {
  return typeof value === 'number' && Number.isFinite(value)
    ? new Intl.NumberFormat('pt-BR', {style:'percent', minimumFractionDigits:1, maximumFractionDigits:1}).format(value) : '—';
}
export function day(value) {
  if (typeof value !== 'string' || !/^\d{4}-\d{2}-\d{2}$/.test(value)) return 'Data não informada';
  return value.split('-').reverse().join('/');
}
export function moment(value) {
  const date = value ? new Date(value) : null;
  return date && !Number.isNaN(date.getTime()) ? date.toLocaleString('pt-BR') : 'Sem atualização confirmada';
}
export function validRange(start, end) {
  const valid = n => (typeof n === 'number' || typeof n === 'string') && String(n).trim() !== '' && Number.isInteger(Number(n));
  return valid(start) && valid(end) && Number(start) >= 1 && Number(end) <= 38 && Number(start) <= Number(end);
}
export function classifyMatches(rows, today) {
  const finished = [], upcoming = [], pending = [];
  for (const row of rows) {
    if (Number.isInteger(row.hg) && Number.isInteger(row.ag)) finished.push(row);
    else if (typeof row.date === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(row.date) && row.date >= today) upcoming.push(row);
    else pending.push(row);
  }
  const chronological = (a,b) => String(a.date || '').localeCompare(String(b.date || ''));
  return {finished:finished.sort((a,b)=>chronological(b,a)), upcoming:upcoming.sort(chronological), pending:pending.sort(chronological)};
}
export function fixturesInRange(rows, start, end) {
  return rows.filter(row=>Number.isInteger(row.round) && row.round >= Number(start) && row.round <= Number(end))
    .slice().sort((a,b)=>String(a.date).localeCompare(String(b.date)) || String(a.id).localeCompare(String(b.id)));
}

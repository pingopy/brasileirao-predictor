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
export function validateGameFilters(filters={}) {
  const {dateFrom='',dateTo='',roundFrom='',roundTo=''}=filters;
  for(const value of [dateFrom,dateTo]) {
    if(value==='')continue;
    const parsed=typeof value==='string'&&/^\d{4}-\d{2}-\d{2}$/.test(value)?new Date(value+'T00:00:00Z'):null;
    if(!parsed||Number.isNaN(parsed.getTime())||parsed.toISOString().slice(0,10)!==value)throw new Error('Informe datas válidas para os jogos.');
  }
  if(dateFrom&&dateTo&&dateFrom>dateTo)throw new Error('A data inicial deve ser anterior ou igual à final.');
  for(const value of [roundFrom,roundTo])if(value!==''&&!validRange(value,value))throw new Error('As rodadas devem ser inteiras de 1 a 38.');
  if(roundFrom!==''&&roundTo!==''&&Number(roundFrom)>Number(roundTo))throw new Error('A rodada inicial deve ser menor ou igual à final.');
  return {dateFrom,dateTo,roundFrom,roundTo};
}
export function filterGames(rows,filters={}) {
  const {dateFrom,dateTo,roundFrom,roundTo}=validateGameFilters(filters);
  return rows.filter(row=>{
    if(dateFrom&&(!row.date||row.date<dateFrom))return false;
    if(dateTo&&(!row.date||row.date>dateTo))return false;
    if((roundFrom!==''||roundTo!=='')&&!Number.isInteger(row.round))return false;
    if(roundFrom!==''&&row.round<Number(roundFrom))return false;
    if(roundTo!==''&&row.round>Number(roundTo))return false;
    return true;
  });
}

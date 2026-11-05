import test from 'node:test';
import assert from 'node:assert/strict';
import {filterGames,validateGameFilters} from '../lib/presentation.mjs';
const rows=[{id:'a',date:'2026-11-03',round:34},{id:'b',date:'2026-11-04',round:34},{id:'c',date:'2026-11-05',round:35},{id:'missing',date:null,round:null}];
test('datas e rodadas se combinam com limites inclusivos',()=>{
  assert.deepEqual(filterGames(rows,{dateFrom:'2026-11-03',dateTo:'2026-11-05',roundFrom:'34',roundTo:'34'}).map(r=>r.id),['a','b']);
  assert.deepEqual(filterGames(rows,{dateFrom:'2026-11-05',dateTo:'2026-11-05'}).map(r=>r.id),['c']);
});
test('filtros vazios preservam dados e não alteram a entrada',()=>{
  const before=JSON.stringify(rows);assert.deepEqual(filterGames(rows,{}),rows);assert.equal(JSON.stringify(rows),before);
});
test('rejeita datas impossíveis e intervalos inválidos',()=>{
  for(const filters of [{dateFrom:'2026-02-31'},{dateFrom:'2026-11-05',dateTo:'2026-11-03'},{roundFrom:0},{roundFrom:'3.5'},{roundFrom:true},{roundFrom:'35',roundTo:'34'}])assert.throws(()=>validateGameFilters(filters));
});
test('filtros unilaterais não inventam data nem rodada',()=>{
  assert.deepEqual(filterGames(rows,{dateFrom:'2026-11-04'}).map(r=>r.id),['b','c']);
  assert.deepEqual(filterGames(rows,{roundTo:'34'}).map(r=>r.id),['a','b']);
});

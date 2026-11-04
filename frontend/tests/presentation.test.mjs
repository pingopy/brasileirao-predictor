import test from 'node:test';
import assert from 'node:assert/strict';
import {percent, day, moment, validRange, classifyMatches, fixturesInRange} from '../lib/presentation.mjs';
test('percentuais preservam zero e não inventam valores ausentes',()=>{
  assert.match(percent(0), /0,0/); assert.match(percent(0.12), /12,0/);
  for (const value of [null, undefined, NaN, Infinity, '0']) assert.equal(percent(value), '—');
});
test('datas são apresentadas sem deslocamento de fuso',()=>{
  assert.equal(day('2026-11-02'),'02/11/2026'); assert.equal(day(null),'Data não informada');
  assert.equal(moment('inválido'),'Sem atualização confirmada');
});
test('intervalos rejeitam vazios, booleanos, decimais e inversão',()=>{
  assert.equal(validRange('34','36'),true);
  for (const pair of [['',38], [true,5], [1.5,4], [38,1], [0,3], [1,39], [null,3]]) assert.equal(validRange(...pair),false);
});
test('futuros, pendências antigas e resultados ficam separados',()=>{
  const rows=[{id:'old',date:'2026-11-03',hg:null,ag:null},{id:'future',date:'2026-11-05',hg:null,ag:null},{id:'zero',date:'2026-11-02',hg:0,ag:0}];
  const copy=JSON.stringify(rows), groups=classifyMatches(rows,'2026-11-04');
  assert.deepEqual(groups.upcoming.map(r=>r.id),['future']); assert.deepEqual(groups.pending.map(r=>r.id),['old']);
  assert.deepEqual(groups.finished.map(r=>r.id),['zero']); assert.equal(JSON.stringify(rows),copy);
});
test('seleção por confronto respeita intervalo inclusivo sem alterar a lista',()=>{
  const rows=[{id:'b',round:36,date:'2026-11-10'},{id:'a',round:34,date:'2026-11-02'},{id:'c',round:33,date:'2026-10-20'}];
  assert.deepEqual(fixturesInRange(rows,34,36).map(r=>r.id),['a','b']); assert.equal(rows[0].id,'b');
});

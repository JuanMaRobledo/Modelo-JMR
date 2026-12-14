import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {runInNewContext} from 'node:vm';

const page = readFileSync(new URL('../docs/screener.html', import.meta.url), 'utf8');
const classify = runInNewContext(page.slice(page.indexOf('  function positive('),
  page.indexOf('  $("rules").textContent')) + '\nclassify');
function example() {
  return {
    tier: 'Muy buena',
    metrics: {roic_median_5y: .12, net_debt_to_ebitda: 3, fcf_positive_last_5y: 4,
      eps_cagr_5y: .1, revenue_cagr_5y: .05},
    valuation: {pe: 15, peg: 1.5, fcf_yield: .05, multiples: {ev_ebitda: {current: 10}}}
  };
}
test('Umbrales inclusivos y estrategias independientes', () => {
  const r = example();
  assert.equal(classify(r).label, 'Ambas');
  r.valuation.fcf_yield = .04;
  assert.equal(classify(r).label, 'GARP');
  r.valuation.fcf_yield = .05;
  r.metrics.eps_cagr_5y = null;
  assert.equal(classify(r).label, 'Value');
});
test('No confunde pérdidas, datos ausentes o financieras con descuentos', () => {
  for (const obj of [{tier:'Excluida (financiera)'}, {tier:'No pasa filtros'}, {metrics:{}},
    {valuation:{...example().valuation,pe:-1}}, {valuation:null}]) {
    assert.equal(classify({...example(), ...obj}).label, '—');
  }
});
test('Un múltiplo negativo no cuenta y se exige historia suficiente', () => {
  const r = example();
  r.valuation.multiples.ev_ebitda.current = -1;
  r.valuation.p_fcf = 10;
  r.valuation.p_fcf_vs_hist = -.2;
  r.valuation.multiples.p_fcf = {hist_years:4};
  assert.equal(classify(r).value, false);
  r.valuation.multiples.p_fcf.hist_years++;
  assert.equal(classify(r).value, true);
});

test('Valoración histórica: límites de descuento, prima e historial ausente', () => {
  const label = runInNewContext(page.slice(page.indexOf('  function priceLabel('),
    page.indexOf('  function repriced(')) + '\npriceLabel');
  assert.equal(label(-.20), 'Barata vs su historia');
  assert.equal(label(-.05), 'Algo bajo su historia');
  assert.equal(label(.10), 'En linea con su historia');
  assert.equal(label(.101), 'Cara vs su historia');
  assert.equal(label(null), 'Sin historia');
});

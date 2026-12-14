"""Rotación del catálogo mundial, conservando los filtros del motor JMR."""
import json
import math
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.parse import quote

import requests
from jmr_valuation.io.sec_edgar_loader import AnnualSeries
from jmr_valuation.screener.data import RateLimiter
from jmr_valuation.screener.metrics import compute_metrics, share_counts
from jmr_valuation.screener.scoring import score_metrics
from jmr_valuation.screener.valuation import value_snapshot

ROOT = Path('docs/screener')
LIMIT = RateLimiter(2)
FIELDS = dict(revenue='TotalRevenue', ebit='OperatingIncome', da='DepreciationAndAmortization',
              diluted_shares_avg='DilutedAverageShares', long_term_debt='TotalDebt',
              cash='CashCashEquivalentsAndShortTermInvestments', equity='StockholdersEquity',
              net_income='NetIncome', operating_cash_flow='OperatingCashFlow',
              capex='CapitalExpenditure', tax_expense='TaxProvision', pretax_income='PretaxIncome',
              cogs='CostOfRevenue', interest_expense='InterestExpense',
              share_based_comp='StockBasedCompensation')
OPTIONAL = {'interest_expense','share_based_comp','cogs'}


def fetch(path, **params):
    LIMIT.wait()
    response = requests.get('https://query1.finance.yahoo.com/'+path, params=params,
                            headers={'User-Agent':'Mozilla/5.0'}, timeout=15)
    response.raise_for_status()
    return response.json()


def annual(ticker, end):
    response = fetch('ws/fundamentals-timeseries/v1/finance/timeseries/'+quote(ticker,safe=''),
                     type=','.join('annual'+f for f in FIELDS.values()),
                     period1=end-4*366*86400, period2=end)
    rows = {}
    for block in response['timeseries']['result'] or []:
        for key, field in FIELDS.items():
            for item in block.get('annual'+field) or []:
                value = (item.get('reportedValue') or {}).get('raw')
                if isinstance(value,(int,float)) and math.isfinite(value):
                    rows.setdefault(item['asOfDate'], {})[key] = (value,item.get('currencyCode'))
    return rows


def series_for(ticker, name, rows, currency):
    dates = sorted(rows)[-6:]
    if len(dates)<6 or any(not 320 <= (date.fromisoformat(b)-date.fromisoformat(a)).days <= 410
                           for a,b in zip(dates,dates[1:])):
        raise ValueError('Se requieren seis cierres anuales consecutivos')
    fields = {k:[] for k in FIELDS}
    for day in dates:
        for k in fields:
            if k not in rows[day] and k not in OPTIONAL:
                raise ValueError('Falta '+FIELDS[k])
            value, unit = rows[day].get(k,(0,currency))
            if k!='diluted_shares_avg' and unit!=currency:
                raise ValueError('Monedas incompatibles')
            if k=='diluted_shares_avg' and value<=0:
                raise ValueError('Acciones no verificadas')
            fields[k].append(abs(value) if k in ('capex','interest_expense') else value)
    # TotalDebt incluye deuda corriente. No duplicarla. Últimos 12 meses al cierre FY.
    trailing = {'ltm_'+k:v[-1] for k,v in fields.items()
                if k not in ('equity','cash','long_term_debt')}
    return AnnualSeries(ticker=ticker, company_name=name, fiscal_year_ends=dates,
                        current_debt=[0]*6, shares_outstanding=fields['diluted_shares_avg'],
                        **fields, **trailing)


def evaluate(item):
    ticker,name,_,_,sector,_ = item
    result = dict(ticker=ticker, fundamentals_as_of=date.today().isoformat())
    if sector == 'Financials':
        return dict(result,tier='Excluida (financiera)',error='Requiere comprobar actividad financiera')
    try:
        rows = annual(ticker,int(time.time()))
        if len(rows)>=2 and len(rows)<6:
            end = int(datetime.fromisoformat(min(rows)).replace(tzinfo=timezone.utc).timestamp())
            older = annual(ticker,end)
            rows = {**older,**rows}
        if len(rows)<6:
            raise ValueError('Historia insuficiente para los cinco años de crecimiento')
        chart = fetch('v8/finance/chart/'+quote(ticker,safe=''),range='10y',interval='1wk',events='split')['chart']['result'][0]
        meta = chart['meta']
        unit = meta['currency']
        currency,scale = {'GBp':('GBP',.01),'GBX':('GBP',.01),'ZAc':('ZAR',.01),'ILA':('ILS',.01)}.get(unit,(unit,1))
        series = series_for(ticker,name,rows,currency)
        if share_counts(series)[0] != series.diluted_shares_avg:
            raise ValueError("Revisar escala de acciones o splits")
        def day(ts):
            return datetime.fromtimestamp(ts,timezone.utc).date().isoformat()
        if any(day(s['date'])>series.fiscal_year_ends[-1] for s in
               chart.get('events',{}).get('splits',{}).values()):
            raise ValueError('Split posterior al cierre pendiente de conciliación')
        prices = [(day(t),p*scale) for t,p in zip(chart['timestamp'],chart['indicators']['quote'][0]['close']) if p and p>0]
        if not prices:
            raise ValueError('Faltan precios')
        prices[-1] = (day(meta['regularMarketTime']),meta['regularMarketPrice']*scale)
        m = compute_metrics(series)
        quality = score_metrics(m)
        valuation = value_snapshot(series,prices,eps_growth=m.eps_cagr_5y)
        return dict(result, currency=currency,quote_scale=scale,metrics=m.as_dict(),tier=quality.tier,
                    score=quality.score,quality=vars(quality),valuation=valuation.as_dict() if valuation else None)
    except ValueError as exc:
        return dict(result,tier='Historia insuficiente',error=str(exc)[:120])
    except (requests.RequestException,KeyError,IndexError,TypeError,ArithmeticError):
        return None


def main():
    catalog = json.loads((ROOT/'mercados.json').read_text())
    us = {r['ticker'] for r in json.loads((ROOT/'resultados.json').read_text())['results']
          if r.get('region','EE. UU.')=='EE. UU.' and r.get('valuation')}
    path = ROOT/'internacional.json'
    saved = json.loads(path.read_text()) if path.exists() else {}
    available = {item[0]:item for item in catalog['rows'] if item[0] not in us}
    saved = {t:r for t,r in saved.items() if t in available}
    groups = {}
    for item in available.values():
        groups.setdefault(catalog['markets'][item[2]][0],[]).append(item)
    # Reservar capacidad en cada corrida para todas las regiones.
    batch = []
    for region,items in groups.items():
        size = {'Europa':500,'Latinoamérica':150,'EE. UU.':200,'Asia y Oceanía':300}.get(region,80)
        items.sort(key=lambda item:(max(saved.get(item[0],{}).get('fundamentals_as_of',''),saved.get(item[0],{}).get('last_attempt','')),item[0]))
        batch.extend(items[:size])
    with ThreadPoolExecutor(max_workers=4) as pool:
        for item,row in zip(batch,pool.map(evaluate,batch)):
            if row is None:
                row = saved.get(item[0], dict(ticker=item[0],tier='Sin datos',error='Proveedor no disponible'))
                row['last_attempt'] = date.today().isoformat()
            saved[item[0]] = row
    path.write_text(json.dumps(saved,ensure_ascii=False,separators=(',',':'),allow_nan=False))
    print(len(batch),'consultas programadas;',sum(bool(r.get('valuation')) for r in saved.values()),'con valoración')


if __name__=='__main__':
    main()

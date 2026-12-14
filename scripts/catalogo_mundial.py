"""Catálogo Yahoo Finance de FinanceDatabase (licencia MIT adjunta)."""
import bz2
import csv
import json
from pathlib import Path
from urllib.request import urlopen
from tempfile import TemporaryDirectory
from collections import Counter

URL = 'https://raw.githubusercontent.com/JerBouma/FinanceDatabase/main/compression/equities.bz2'
OUTPUT = Path('docs/screener/mercados.json')
REGIONS = {
    'EE. UU.': 'NYQ NGM NMS NCM ASE BTS PCX PNK OQB OID OEM OQX',
    'Latinoamérica': 'MEX SAO BUE SGO CCS BVC',
    'Europa': 'FRA HAM MUN BER DUS STU GER WSE IOB LSE HAN MIL TLO VIE CPH MCE STO BUD OSL PAR ISE ATH AQS AMS HEL EBS BRU MCX ENX LIS ICE LIT PRA TAL RIS SAT',
    'Canadá': 'VAN CNQ TOR NEO',
    'Asia y Oceanía': 'SHZ KSC HKG KLS KOE ASX TAI TWO JPX SAP FKA SES BSE NSE SET SHH JKT CSE NSI NZE',
    'África y Oriente Medio': 'JNB SAU TLV DOH IST DFM KUW NAI CAI',
}
REGION = {code: name for name, codes in REGIONS.items() for code in codes.split()}


def build(stream):
    markets, rows = {}, {}
    for item in csv.DictReader(stream):
        ticker = item['symbol'].strip().upper()
        if item['delisted'].lower() != 'false' or not ticker:
            continue
        code = item['exchange']
        markets[code] = [REGION.get(code, 'Otros'), item['market'] or 'Sin bolsa identificada']
        rows[ticker] = [ticker, item['name'], code, item['currency'], item['sector'], item['country']]
    return {'markets': markets, 'rows': list(rows.values())}


def save(data):
    if len(data['rows']) < 50000:
        raise ValueError('Catálogo incompleto')
    print(Counter(data['markets'][r[2]][0] for r in data['rows']))
    OUTPUT.write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':')), encoding='utf8')


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        path = Path(tmp)/'equities.bz2'
        with urlopen(URL, timeout=90) as response:
            path.write_bytes(response.read())
        with bz2.open(path, 'rt', encoding='utf8') as stream:
            save(build(stream))

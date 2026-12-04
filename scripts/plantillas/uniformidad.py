#!/usr/bin/env python3
"""Uniformidad de períodos: en cada hoja con columnas por período, la columna E debe ser la fórmula de F trasladada una
columna a la izquierda, y D la de E (todas las filas con fórmula). Detecta referencias «al período previo» mal apuntadas.
Uso: python3 -I uniformidad.py CAND.xlsx [--json]   (exit 1 si hay diferencias)"""
import sys, json, re, warnings; warnings.filterwarnings('ignore')
import openpyxl
from openpyxl.formula.translate import Translator
PER = ['JMR Estados','Income Statement','Balance Sheet','Cash Flow Statement','Ratios','Entradas históricas auxiliares','JMR Indicadores','JMR Flujos detalle']
BASE_B = ('Income Statement', 'Balance Sheet', 'Cash Flow Statement', 'Entradas históricas auxiliares')  # B-based: C también debe ser D trasladada
def norm(v): return re.sub(r'"FY \d+"', '"FY #"', v.replace('$', '')) if isinstance(v, str) else v
def main(p, as_json=False):
    wb = openpyxl.load_workbook(p); dif = []; n = 0
    for h in PER:
        if h not in wb.sheetnames: continue
        ws = wb[h]
        for r in range(1, ws.max_row + 1):
            pares = (('E', 'F'), ('D', 'E')) + ((('C', 'D'),) if h in BASE_B and r > 1 else ())
            for dst, src in pares:
                a, b = ws[f'{dst}{r}'].value, ws[f'{src}{r}'].value
                if not (isinstance(b, str) and b.startswith('=')): continue
                n += 1
                esp = Translator(b, origin=f'{src}{r}').translate_formula(f'{dst}{r}')
                if not isinstance(a, str) or norm(a) != norm(esp): dif.append((h, f'{dst}{r}', a, esp))
    if as_json: print(json.dumps({'comparadas': n, 'diferencias': dif}, ensure_ascii=False))
    else:
        print(f'fórmulas comparadas {n:,} · diferencias {len(dif)}')
        for d in dif[:15]: print('  ', d)
    return 1 if dif else 0
if __name__ == '__main__': sys.exit(main(sys.argv[1], '--json' in sys.argv))

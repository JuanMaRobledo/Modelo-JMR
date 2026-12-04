#!/usr/bin/env python3
"""Regresión numérica: valores recalculados (LibreOffice, iteración activa) de la plantilla base vs la optimizada.
Uso: regresion.py SNAP_BASE.pkl SNAP_OPT.pkl MAPA.json   (snapshots de recalc_snapshot.py)"""
import sys, pickle, json
a, b, m = pickle.load(open(sys.argv[1],'rb')), pickle.load(open(sys.argv[2],'rb')), json.load(open(sys.argv[3]))
per, rat, elim = set(m['periodo']), m.get('ratios', {}), set(m['eliminadas'])
def eq(x, y):
    if isinstance(x,(int,float)) and isinstance(y,(int,float)): return abs(x-y) <= 1e-9*max(1,abs(x))
    return x == y
BASE_B = {'Income Statement','Balance Sheet','Cash Flow Statement','Entradas históricas auxiliares'}  # primera columna de datos = B: el período nuevo es C
IND_B = m.get('indicadores_b_desde')  # primera fila (índice 0) del bloque B apilado en JMR Indicadores (Colombia)
def col(c, s=None, r=None): return c+1 if c >= (2 if (s in BASE_B or s in rat or (s == 'JMR Indicadores' and IND_B is not None and r is not None and r >= IND_B)) else 3) else c
tot = bad = 0; filas = []; cat = {'colD': 0, 'derivadas': 0, 'iteracion': 0, 'otras': 0}; otras = []
for s, d in a.items():
    if s in elim: continue
    if s in rat:
        dest, off = b['Ratios'], rat[s]['filaInicio']; f = lambda r, c, s=s: (r+off, col(c, s))
    elif s in per: dest = b[s]; f = lambda r, c, s=s: (r, col(c, s, r))
    else: dest = b[s]; f = lambda r, c: (r, c)
    n = x = 0; ej = []
    for (r, c), v in d.items():
        w = dest.get(f(r, c)); n += 1
        if not eq(v, w):
            x += 1
            if len(ej) < 3: ej.append((r+1, c+1, v, w))
            # clasificación: la columna D nueva nace vacía; E (antes D) tiene por período previo a D (antes C)
            if (s in BASE_B and c == 2) or (s == 'JMR Indicadores' and IND_B is not None and r >= IND_B and c == 2) or (s in per and s not in BASE_B and c == 3) or (s in rat and c == 2): cat['colD'] += 1
            elif s == 'Option value': cat['iteracion'] += 1          # hoja inestable del original (#NUM!, iteración LibreOffice)
            elif s in ('JMR Estados', 'JMR Inicio') and (s == 'JMR Inicio' or c == 2): cat['derivadas'] += 1   # contadores/estado derivados de E
            else: cat['otras'] += 1; otras.append((s, r+1, c+1, v, w))
    tot += n; bad += x; filas.append((s, n, x, ej))
for s, n, x, ej in filas:
    if x: print('DIF', s, n, x, ej)
print(f'celdas comparadas {tot:,} · diferencias {bad} · hojas {len(filas)}')
print('  clasificación:', cat)
for o in otras[:10]: print('  OTRA', o)
sys.exit(1 if cat['otras'] else 0)

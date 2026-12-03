#!/usr/bin/env python3
"""Optimización estructural de una plantilla JMR V2 (sin tocar el motor Damodaran).
 1. Inserta una columna de período (10 FY + LTM = 11 columnas de datos) en las hojas con columnas por período.
 2. Elimina las vistas duplicadas «Estado de resultados / Balance general / Flujo de efectivo» (0 consumidores;
    el formato aprobado es Income Statement / Balance Sheet / Cash Flow Statement).
 3. Consolida las 7 hojas de ratios del patrón AAPL en una sola hoja «Ratios» (moveRange: las referencias se actualizan).
Uso: python3 -I optimizar_plantilla.py ENTRADA.xlsx SALIDA.xlsx MAPA.json"""
import sys, json, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lo_util as lo
from com.sun.star.table import CellRangeAddress, CellAddress
PERIODO = ['JMR Estados','Income Statement','Balance Sheet','Cash Flow Statement','Trailing Valuation','Forward Valuation',
           'Dividendos','Márgenes','Eficiencia de capital','Salud Financiera','Por acción','Entradas históricas auxiliares','JMR Indicadores']
VISTAS = ['Estado de resultados','Balance general','Flujo de efectivo']
RATIOS = ['Trailing Valuation','Forward Valuation','Dividendos','Márgenes','Eficiencia de capital','Salud Financiera','Por acción']
COL_NUEVA = 3  # insertar antes de la columna D
KEEP = {'N/D','Por completar'}
def usado(sh):
    cur = sh.createCursor(); cur.gotoEndOfUsedArea(False); a = cur.RangeAddress; return a.EndRow, a.EndColumn

_REF = re.compile(r"(?<![\w.$'])((?:\$?(?:'[^']+'|[A-Za-z_]\w*)\.)?)(\$?)([A-Z]{1,3})(\$?)(\d+)(?::((?:\$?(?:'[^']+'|[A-Za-z_]\w*)\.)?)(\$?)([A-Z]{1,3})(\$?)(\d+))?(?![\w(.])")
def _hoja(pref, propia):
    n = pref.replace('$', '').rstrip('.').strip("'")
    return n or propia
def _previo(f, propia):
    """Tras insertar la columna D, las fórmulas de E (antes D) que apuntan al período previo siguen apuntando a C.
    Refs relativas a C -> D; rangos relativos C:E (ventana previo+actual) -> D:E. Solo hojas con columna insertada."""
    def sub(m):
        p1, d1, c1, e1, r1, p2, d2, c2, e2, r2 = m.groups()
        if _hoja(p1, propia) not in PERIODO: return m.group(0)
        if c2 is None:
            if c1 == 'C' and not d1: return '%s%sD%s%s' % (p1, d1, e1, r1)
            return m.group(0)
        if c1 == 'C' and not d1 and ((c2 == 'C' and not d2) or (c2 == 'E' and not d2)):
            return '%s%sD%s%s:%s%s%s%s%s' % (p1, d1, e1, r1, p2, d2, 'D' if c2 == 'C' else c2, e2, r2)
        return m.group(0)
    return _REF.sub(sub, f)
def corregir_previo(sh, nombre, er, mapa):
    n = 0
    for r in range(er + 1):
        c = sh.getCellByPosition(4, r)
        f = c.getFormula()
        if not f.startswith('=') or c.getArrayFormula(): continue
        g = _previo(f, nombre)
        if g != f: c.setFormula(g); n += 1
    mapa.setdefault('previo_corregido', {})[nombre] = n
def insertar_columna(doc, nombre):
    doc.Sheets.getByName(nombre).Columns.insertByIndex(COL_NUEVA, 1)

def renumerar_fy(doc, nombre, mapa):
    """Etiquetas de reserva «FY n» dentro de fórmulas: la columna de índice i (C=2) es el período n=i-1 (11 columnas)."""
    sh = doc.Sheets.getByName(nombre); er, ec = usado(sh); k = 0
    pat = re.compile(r'"FY \d+"')
    for c in range(3, ec + 1):
        for r in range(er + 1):
            cell = sh.getCellByPosition(c, r); f = cell.getFormula()
            if f.startswith('=') and '"FY ' in f and not cell.getArrayFormula():
                g = pat.sub('"FY %d"' % (c - 1), f)
                if g != f: cell.setFormula(g); k += 1
    mapa.setdefault('fy_renumerado', {})[nombre] = k
def insertar_periodo(doc, nombre, mapa):
    """Fase 2 (con la columna ya insertada en TODAS las hojas): corrige E y clona E en D."""
    sh = doc.Sheets.getByName(nombre); er, ec = usado(sh)
    corregir_previo(sh, nombre, er, mapa)  # E apunta a D (período previo) antes de clonar E en D
    sa = sh.getCellRangeByPosition(4, 0, 4, er).RangeAddress  # columna E (antes D)
    dst = CellAddress(); dst.Sheet = sa.Sheet; dst.Column = COL_NUEVA; dst.Row = 0
    sh.copyRange(dst, sa)
    for r in range(er + 1):
        c = sh.getCellByPosition(COL_NUEVA, r)
        if c.getFormula().startswith('='): continue
        if c.getString() in KEEP: continue
        if c.getFormula() != '': c.setFormula('')  # constantes de datos: la columna nueva nace vacía
    sh.Columns.getByIndex(COL_NUEVA).Width = sh.Columns.getByIndex(4).Width
    mapa['periodo'].append(nombre)
def ajustar_control_ejercicios(doc, mapa):
    """El control original exigía exactamente 10 años (COUNT=10, 9 diferencias de 1). Con 10 FY + LTM: los años numéricos
    presentes deben ser únicos y consecutivos (la columna LTM no es numérica)."""
    sh = doc.Sheets.getByName('JMR Estados'); er, ec = usado(sh)
    for r in range(er + 1):
        if sh.getCellByPosition(0, r).getString().startswith('Ejercicios consecutivos'):
            rng = 'C3:M3'
            sh.getCellByPosition(2, r).setFormula('=IF(COUNT(%s)=0;"";IF(AND(MAX(%s)-MIN(%s)=COUNT(%s)-1;SUMPRODUCT((%s<>"")*(COUNTIF(%s;%s)>1))=0);"OK";"REVISAR"))' % ((rng,)*7))
            mapa['control_ejercicios'] = r + 1

def ajustar_contadores(doc, mapa):
    """Contadores «PENDIENTE»/«N/D» y umbral de «OK» del resumen: la columna sin año no cuenta (el LTM adicional es opcional);
    el umbral de OK pasa de 40 fijo a 4 controles por columna con encabezado."""
    sh = doc.Sheets.getByName('JMR Estados'); er, ec = usado(sh); n = 0
    pat = re.compile(r'COUNTIF\(([A-Z]+)(\d+):([A-Z]+)(\d+);"(PENDIENTE|N/D)"\)')
    for r in range(er + 1):
        for c in range(ec + 1):
            cell = sh.getCellByPosition(c, r); f = cell.getFormula()
            if not f.startswith('=') or cell.getArrayFormula(): continue
            g = pat.sub(lambda m: 'SUMPRODUCT((%s%s:%s%s="%s")*(%s$3:%s$3<>""))' % (m.group(1), m.group(2), m.group(3), m.group(4), m.group(5), m.group(1), m.group(3)), f)
            g = re.sub(r'(COUNTIF\([A-Z]+\d+:[A-Z]+\d+;"OK"\))<40', r'\1<4*COUNTA(C3:M3)', g)
            if g != f: cell.setFormula(g); n += 1
    mapa['contadores_ajustados'] = n
def consolidar_ratios(doc, mapa):
    S = doc.Sheets
    S.insertNewByName('Ratios', S.Count)
    dest = S.getByName('Ratios'); fila = 0; mapa['ratios'] = {}
    for n in RATIOS:
        sh = S.getByName(n); er, ec = usado(sh)
        t = dest.getCellByPosition(0, fila); t.setString(n); t.CharWeight = 150; t.CharHeight = 12; t.CharColor = 0x1F3864
        fila += 1
        src = sh.getCellRangeByPosition(0, 0, ec, er).RangeAddress
        da = CellAddress(); da.Sheet = dest.RangeAddress.Sheet; da.Column = 0; da.Row = fila
        sh.moveRange(da, src)
        for c in range(ec + 1): dest.Columns.getByIndex(c).Width = max(dest.Columns.getByIndex(c).Width, sh.Columns.getByIndex(c).Width) if False else dest.Columns.getByIndex(c).Width
        mapa['ratios'][n] = {'filaInicio': fila, 'filas': er + 1}
        fila += er + 3
    dest.Columns.getByIndex(0).Width = 7500
    for c in range(1, 14): dest.Columns.getByIndex(c).Width = 2600
    for n in RATIOS: S.removeByName(n)
def main(ent, sal, mp):
    proc, desk = lo.start(); mapa = {'periodo': [], 'eliminadas': []}
    try:
        doc = lo.load(desk, ent); doc.IsIterationEnabled = True; doc.IterationCount = 1000; doc.IterationEpsilon = 1e-9
        presentes = [n for n in PERIODO if doc.Sheets.hasByName(n)]
        for n in presentes: insertar_columna(doc, n)
        for n in presentes: insertar_periodo(doc, n, mapa)
        for n in presentes: renumerar_fy(doc, n, mapa)
        ajustar_control_ejercicios(doc, mapa); ajustar_contadores(doc, mapa)
        for n in VISTAS:
            if doc.Sheets.hasByName(n): doc.Sheets.removeByName(n); mapa['eliminadas'].append(n)
        if all(doc.Sheets.hasByName(n) for n in RATIOS): consolidar_ratios(doc, mapa)
        for _ in range(3): doc.calculateAll()
        lo.save_xlsx(doc, sal); doc.close(True)
    finally: proc.terminate()
    json.dump(mapa, open(mp, 'w'), ensure_ascii=False, indent=1); print('ok', mapa['periodo'], mapa['eliminadas'])
if __name__ == '__main__': main(*sys.argv[1:4])

#!/usr/bin/env python3
"""Optimización estructural de una plantilla JMR V2 (sin tocar el motor Damodaran).
 1. Inserta una columna de período (10 FY + LTM = 11 columnas de datos) en las hojas con columnas por período.
 2. Elimina las vistas duplicadas «Estado de resultados / Balance general / Flujo de efectivo» (0 consumidores;
    el formato aprobado es Income Statement / Balance Sheet / Cash Flow Statement).
 3. Consolida las 7 hojas de ratios del patrón AAPL en una sola hoja «Ratios» (moveRange: las referencias se actualizan).
Uso: python3 -I optimizar_plantilla.py ENTRADA.xlsx SALIDA.xlsx MAPA.json"""
import sys, json, os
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
def insertar_periodo(doc, nombre, mapa):
    sh = doc.Sheets.getByName(nombre); er, ec = usado(sh)
    sh.Columns.insertByIndex(COL_NUEVA, 1)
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
        for n in PERIODO:
            if doc.Sheets.hasByName(n): insertar_periodo(doc, n, mapa)
        ajustar_control_ejercicios(doc, mapa)
        for n in VISTAS:
            if doc.Sheets.hasByName(n): doc.Sheets.removeByName(n); mapa['eliminadas'].append(n)
        if all(doc.Sheets.hasByName(n) for n in RATIOS): consolidar_ratios(doc, mapa)
        for _ in range(3): doc.calculateAll()
        lo.save_xlsx(doc, sal); doc.close(True)
    finally: proc.terminate()
    json.dump(mapa, open(mp, 'w'), ensure_ascii=False, indent=1); print('ok', mapa['periodo'], mapa['eliminadas'])
if __name__ == '__main__': main(*sys.argv[1:4])

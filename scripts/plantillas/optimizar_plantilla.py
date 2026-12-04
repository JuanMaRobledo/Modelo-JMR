#!/usr/bin/env python3
"""Optimización estructural de una plantilla JMR V2 (sin tocar el motor Damodaran).
 1. Inserta una columna de período (10 FY + LTM = 11 columnas de datos) en las hojas con columnas por período.
 2. Elimina las vistas duplicadas «Estado de resultados / Balance general / Flujo de efectivo» (0 consumidores;
    el formato aprobado es Income Statement / Balance Sheet / Cash Flow Statement).
 3. Consolida las 7 hojas de ratios del patrón AAPL en una sola hoja «Ratios» (moveRange: las referencias se actualizan).
Uso: python3 -I optimizar_plantilla.py ENTRADA.xlsx SALIDA.xlsx MAPA.json [ORIGINAL_DAMODARAN.xlsx]
(con el original de Damodaran: restaura notas/comentarios que el maestro hubiera perdido)"""
import sys, json, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lo_util as lo
from com.sun.star.table import CellRangeAddress, CellAddress
PERIODO = ['JMR Estados','Income Statement','Balance Sheet','Cash Flow Statement','Trailing Valuation','Forward Valuation',
           'Dividendos','Márgenes','Eficiencia de capital','Salud Financiera','Por acción','Entradas históricas auxiliares','JMR Indicadores','JMR Flujos detalle']
BASE_B = ['Income Statement','Balance Sheet','Cash Flow Statement','Entradas históricas auxiliares']  # primera columna de datos = B (corresponde a Estados C)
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
def detectar_bloque_b(doc, mapa):
    """En las plantillas Colombia `JMR Indicadores` apila los antiguos bloques de ratios (primera columna de datos = B, referencias a Income/Balance/Cash Flow
    de la misma letra) debajo del bloque propio (primera columna de datos = C). Se registra la primera fila del bloque B para el comparador."""
    if not doc.Sheets.hasByName('JMR Indicadores'): return
    sh = doc.Sheets.getByName('JMR Indicadores'); er, ec = usado(sh)
    pat = re.compile(r"\$?(Income Statement|Balance Sheet|Cash Flow Statement)'?\.?\$?B\$?\d+|(Income Statement|Balance Sheet|Cash Flow Statement)'?!\$?B\$?\d+")
    for r in range(er + 1):
        f = sh.getCellByPosition(1, r).getFormula()
        if f.startswith('=') and re.search(r"(Income Statement|Balance Sheet|Cash Flow Statement)'?[.!]\$?B\$?\d+", f):
            mapa['indicadores_b_desde'] = r; return
def alinear_base_b(doc, nombre, mapa):
    """En las hojas cuya primera columna de datos es B (↔ JMR Estados C), la inserción en D de JMR Estados desplaza la referencia de la columna C a E
    y la columna nueva nunca se mostraría. En el original C era la fórmula de D trasladada una columna (salvo la fila 1): se restaura esa relación."""
    sh = doc.Sheets.getByName(nombre); er, ec = usado(sh); n = 0
    for r in range(1, er + 1):
        d = sh.getCellByPosition(3, r)
        if not d.getFormula().startswith('=') or d.getArrayFormula(): continue
        sa = sh.getCellRangeByPosition(3, r, 3, r).RangeAddress
        dst = CellAddress(); dst.Sheet = sa.Sheet; dst.Column = 2; dst.Row = r
        sh.copyRange(dst, sa); n += 1
    mapa.setdefault('base_b_alineada', {})[nombre] = n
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

# Diseño común (mismos valores que la API de Google): verde = flujo de trabajo, azul = escenarios, gris azulado = estados/indicadores, gris = soporte
VERDE, AZUL, ESTADOS, SOPORTE = 0x2E8C4D, 0x2661BF, 0x404D73, 0x8C8C8C
ORDEN = [('JMR Inicio', VERDE), ('JMR Escenarios', AZUL), ('JMR Sensibilidades', VERDE), ('Income Statement', ESTADOS), ('Balance Sheet', ESTADOS),
         ('Cash Flow Statement', ESTADOS), ('JMR Estados', ESTADOS), ('Ratios', ESTADOS), ('JMR Indicadores', ESTADOS), ('JMR Negocios', AZUL), ('JMR Flujos detalle', ESTADOS),
         ('JMR Conservador', VERDE), ('JMR Base', VERDE), ('JMR Optimista', VERDE), ('JMR Fuentes', SOPORTE), ('JMR Anexos', SOPORTE)]
def es_jmr(n): return n.startswith('JMR') or n in ('Ratios', 'Income Statement', 'Balance Sheet', 'Cash Flow Statement', 'Entradas históricas auxiliares', 'Leeme')
def diseno_final(doc, mapa):
    """Orden y color de pestañas; estados y JMR Estados visibles; TODAS las pestañas de Damodaran visibles (como en el original)."""
    S = doc.Sheets; i = 0
    for n, col in ORDEN:
        if S.hasByName(n):
            sh = S.getByName(n); S.moveByName(n, i); sh.TabColor = col; sh.IsVisible = True; i += 1
    for n in S.ElementNames:
        if not es_jmr(n): S.getByName(n).IsVisible = True
    mapa['orden'] = [n for n, _ in ORDEN if S.hasByName(n)]
def restaurar_notas(doc, orig, mapa):
    """Inserta en las pestañas Damodaran de la candidata las notas del original que falten (celda a celda)."""
    od = lo.load(DESK[0], orig); n = 0; faltantes = []
    import warnings, openpyxl
    with warnings.catch_warnings():
        warnings.simplefilter('ignore'); owb = openpyxl.load_workbook(orig)
    try:
        for nom in od.Sheets.ElementNames:
            if es_jmr(nom) or not doc.Sheets.hasByName(nom): continue
            a = od.Sheets.getByName(nom).Annotations; b = doc.Sheets.getByName(nom)
            have = {(x.Position.Column, x.Position.Row) for x in b.Annotations}
            for k in range(a.Count):
                x = a.getByIndex(k); pos = x.Position
                if (pos.Column, pos.Row) not in have:
                    dst = CellAddress(); dst.Sheet = b.RangeAddress.Sheet; dst.Column = pos.Column; dst.Row = pos.Row
                    txt = x.String
                    if not txt.strip():  # comentario encadenado: LibreOffice no lo lee; se recupera con openpyxl
                        c = owb[nom].cell(row=pos.Row + 1, column=pos.Column + 1).comment
                        txt = c.text.split('Comment:\n', 1)[-1].strip() if c else ''
                    if not txt.strip(): continue
                    b.Annotations.insertNew(dst, txt); n += 1; faltantes.append('%s!%s%d' % (nom, chr(65 + pos.Column) if pos.Column < 26 else pos.Column, pos.Row + 1))
    finally: od.close(True)
    mapa['notas_restauradas'] = faltantes
DESK = [None]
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
def main(ent, sal, mp, orig=None):
    proc, desk = lo.start(); DESK[0] = desk; mapa = {'periodo': [], 'eliminadas': []}
    try:
        doc = lo.load(desk, ent); doc.IsIterationEnabled = True; doc.IterationCount = 1000; doc.IterationEpsilon = 1e-9
        detectar_bloque_b(doc, mapa)
        presentes = [n for n in PERIODO if doc.Sheets.hasByName(n)]
        for n in presentes: insertar_columna(doc, n)
        for n in presentes: insertar_periodo(doc, n, mapa)
        for n in presentes:
            if n in BASE_B: alinear_base_b(doc, n, mapa)
        for n in presentes: renumerar_fy(doc, n, mapa)
        ajustar_control_ejercicios(doc, mapa); ajustar_contadores(doc, mapa)
        for n in VISTAS:
            if doc.Sheets.hasByName(n): doc.Sheets.removeByName(n); mapa['eliminadas'].append(n)
        if all(doc.Sheets.hasByName(n) for n in RATIOS): consolidar_ratios(doc, mapa)
        if orig: restaurar_notas(doc, orig, mapa)
        diseno_final(doc, mapa)
        for _ in range(3): doc.calculateAll()
        lo.save_xlsx(doc, sal); doc.close(True)
    finally: proc.terminate()
    json.dump(mapa, open(mp, 'w'), ensure_ascii=False, indent=1); print('ok', mapa['periodo'], mapa['eliminadas'])
if __name__ == '__main__': main(*sys.argv[1:5])

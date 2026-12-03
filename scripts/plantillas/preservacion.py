#!/usr/bin/env python3
"""Prueba de preservación del motor Damodaran entre una plantilla de referencia y una candidata.
Uso: python3 -I preservacion.py REFERENCIA.xlsx CANDIDATA.xlsx [--json salida.json]
Compara, para cada pestaña que NO es capa JMR: existencia, visibilidad, dimensiones, valor/fórmula
de cada celda, comentarios, listas desplegables (validaciones). Sale con código 1 si hay diferencias."""
import sys, json, openpyxl
JMR_PROPIAS = {'Estado de resultados','Balance general','Flujo de efectivo','Income Statement','Balance Sheet',
 'Cash Flow Statement','Trailing Valuation','Forward Valuation','Dividendos','Márgenes','Eficiencia de capital',
 'Salud Financiera','Por acción','Entradas históricas auxiliares'}
def es_damodaran(n): return not n.startswith('JMR') and n not in JMR_PROPIAS and n not in ('Leeme',)
def _v(v):
    return ('{'+str(v.ref)+'}'+str(v.text)) if hasattr(v,'ref') and hasattr(v,'text') else v
def firma(ws):
    celdas = {c.coordinate: _v(c.value) for r in ws.iter_rows() for c in r if c.value is not None}
    coms = {c.coordinate: c.comment.text for r in ws.iter_rows() for c in r if c.comment}
    dv = sorted((str(d.sqref), d.type, str(d.formula1)) for d in (ws.data_validations.dataValidation if ws.data_validations else []))
    return celdas, coms, dv
def comparar(ref, cand):
    a, b = openpyxl.load_workbook(ref), openpyxl.load_workbook(cand)
    rep = {"ausentes": [], "visibilidad": [], "diferencias": {}, "ok": []}
    for ws in a.worksheets:
        if not es_damodaran(ws.title): continue
        if ws.title not in b.sheetnames: rep["ausentes"].append(ws.title); continue
        wc = b[ws.title]
        if ws.sheet_state != wc.sheet_state: rep["visibilidad"].append(ws.title)
        (ca, ma, da), (cb, mb, db) = firma(ws), firma(wc)
        d = {"celdas": [k for k in set(ca)|set(cb) if ca.get(k)!=cb.get(k)], "comentarios": [k for k in set(ma)|set(mb) if ma.get(k)!=mb.get(k)], "validaciones": da!=db}
        if d["celdas"] or d["comentarios"] or d["validaciones"]: rep["diferencias"][ws.title] = {k:(len(v) if isinstance(v,list) else v) for k,v in d.items()} | {"muestra": sorted(d["celdas"])[:5]}
        else: rep["ok"].append(ws.title)
    rep["aprobada"] = not (rep["ausentes"] or rep["diferencias"])
    return rep
if __name__ == "__main__":
    r = comparar(sys.argv[1], sys.argv[2])
    if '--json' in sys.argv: json.dump(r, open(sys.argv[sys.argv.index('--json')+1],'w'), ensure_ascii=False, indent=1)
    print(f"Damodaran idénticas: {len(r['ok'])} · ausentes: {r['ausentes']} · con diferencias: {list(r['diferencias'])} · cambio de visibilidad: {r['visibilidad']}")
    sys.exit(0 if r["aprobada"] else 1)

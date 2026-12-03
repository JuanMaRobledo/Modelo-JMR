#!/usr/bin/env python3
"""LibreOffice guarda constantes con 15 cifras significativas. Esto restaura el valor binario exacto de la plantilla
original en toda constante numérica que difiera solo por redondeo (<=1e-12 relativo), parcheando el XML de la hoja.
Uso: restaurar_precision.py ORIGINAL.xlsx OPTIMIZADA.xlsx SALIDA.xlsx"""
import sys, re, zipfile, warnings, openpyxl
warnings.filterwarnings('ignore')
orig, opt, out = sys.argv[1:4]
a = openpyxl.load_workbook(orig); b = openpyxl.load_workbook(opt)
zin = zipfile.ZipFile(opt)
wbx = zin.read('xl/workbook.xml').decode(); rel = zin.read('xl/_rels/workbook.xml.rels').decode()
rid = {m.group(2): m.group(1) for m in re.finditer(r'<sheet [^>]*?name="([^"]+)"[^>]*?r:id="([^"]+)"', wbx)}
tgt = {}
for m in re.finditer(r'<Relationship [^>]*>', rel):
    t = m.group(0); i = re.search(r'Id="([^"]+)"', t).group(1); p = re.search(r'Target="([^"]+)"', t).group(1)
    if i in rid: tgt[rid[i].replace('&amp;','&').replace('&apos;',"'")] = 'xl/' + p.lstrip('/').replace('xl/','')
fixes = {}; arr = {}; total = 0
for ws in a.worksheets:
    if ws.title.startswith('JMR') or ws.title not in b.sheetnames or ws.title not in tgt: continue
    wb_ = b[ws.title]; d = {}
    for row in ws.iter_rows():
        for c in row:
            v = c.value
            if isinstance(v, float):
                w = wb_[c.coordinate].value
                if isinstance(w, (int, float)) and w != v and abs(w - v) <= 1e-12 * max(1, abs(v)): d[c.coordinate] = repr(v)
    if d: fixes[tgt[ws.title]] = d; total += len(d)
    for row in ws.iter_rows():  # fórmulas matriciales que LibreOffice degrada a fórmula normal
        for c in row:
            if hasattr(c.value, 'ref') and not hasattr(wb_[c.coordinate].value, 'ref') and isinstance(wb_[c.coordinate].value, str):
                arr.setdefault(tgt[ws.title], {})[c.coordinate] = c.value.ref
zout = zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED)
for it in zin.infolist():
    data = zin.read(it.filename)
    if it.filename in arr:
        s = data.decode('utf-8')
        for ref, rng in arr[it.filename].items(): s = re.sub(r'(<c r="%s"[^>]*>)<f( aca="false")?>' % ref, r'\1<f t="array" ref="%s">' % rng, s); print('matricial restaurada', it.filename, ref)
        data = s.encode('utf-8')
    if it.filename in fixes:
        s = data.decode('utf-8'); d = fixes[it.filename]
        def rep(m):
            ref = m.group(2)
            return m.group(1) + '<v>' + d[ref] + '</v>' if ref in d else m.group(0)
        s = re.sub(r'(<c r="([A-Z]+\d+)"(?![^>]*t="(?:s|str|b|e)")[^>]*>)<v>[^<]*</v>', rep, s)
        data = s.encode('utf-8')
    zout.writestr(it, data)
zout.close(); print('valores restaurados:', total)

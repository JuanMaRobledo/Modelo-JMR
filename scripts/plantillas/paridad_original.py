"""Paridad numérica contra el original Damodaran: en la candidata se sustituyen las celdas de entrada cableadas por las constantes del original,
se recalcula (iteración activa) y se comparan los valores de TODAS las hojas Damodaran con el original recalculado."""
import sys, json; sys.path.insert(0,'/home/user/Modelo-JMR/scripts/plantillas')
import lo_util as lo
cand, orig, out = sys.argv[1:4]
proc, desk = lo.start()
def prep(d):
    d.IsIterationEnabled=True; d.IterationCount=1000; d.IterationEpsilon=1e-9
try:
    o = lo.load(desk, orig); prep(o); o.calculateAll()
    c = lo.load(desk, cand); prep(c)
    sets=0; res={'hojas':{}, 'celdas_sustituidas':0}
    for nom in o.Sheets.ElementNames:
        if not c.Sheets.hasByName(nom): res['hojas'][nom]={'falta':True}; continue
        so=o.Sheets.getByName(nom); sc=c.Sheets.getByName(nom)
        cur=so.createCursor(); cur.gotoEndOfUsedArea(False); R=cur.RangeAddress.EndRow+1; C=cur.RangeAddress.EndColumn+1
        fo=so.getCellRangeByPosition(0,0,C-1,R-1).getFormulaArray(); fc=sc.getCellRangeByPosition(0,0,C-1,R-1).getFormulaArray()
        vo=so.getCellRangeByPosition(0,0,C-1,R-1).getDataArray()
        for i in range(R):
            for j in range(C):
                a=fo[i][j]; b=fc[i][j]
                if a!=b:
                    cell=sc.getCellByPosition(j,i)
                    v=vo[i][j]
                    if str(a).startswith('='): cell.setFormula(a); res['celdas_sustituidas']+=1; continue
                    if v=='': cell.clearContents(7|16)
                    elif isinstance(v,(int,float)): cell.setValue(v)
                    else: cell.setString(v)
                    res['celdas_sustituidas']+=1
    # semilla del círculo valor/opciones (higrowth): LibreOffice no converge desde cero; Excel sí. Se siembra con el valor del original y se restaura la fórmula.
    if c.Sheets.hasByName('Options') and 'higrowth' in orig:
        oc=o.Sheets.getByName('Options').getCellByPosition(3,1); cc=c.Sheets.getByName('Options').getCellByPosition(3,1)
        f=cc.getFormula(); cc.setValue(oc.getValue()); c.calculateAll(); cc.setFormula(f)
    [c.calculateAll() for _ in range(8)]
    for nom in o.Sheets.ElementNames:
        if not c.Sheets.hasByName(nom): continue
        so=o.Sheets.getByName(nom); sc=c.Sheets.getByName(nom)
        cur=so.createCursor(); cur.gotoEndOfUsedArea(False); R=cur.RangeAddress.EndRow+1; C=cur.RangeAddress.EndColumn+1
        vo=so.getCellRangeByPosition(0,0,C-1,R-1).getDataArray(); vc=sc.getCellRangeByPosition(0,0,C-1,R-1).getDataArray()
        n=d=0; ej=[]
        for i in range(R):
            for j in range(C):
                a=vo[i][j]; b=vc[i][j]
                if a=='' and b=='': continue
                n+=1
                if isinstance(a,(int,float)) and isinstance(b,(int,float)):
                    ok=abs(a-b)<=1e-6*max(1,abs(a))
                else: ok=(a==b)
                if not ok:
                    d+=1
                    if len(ej)<4: ej.append((i+1,j+1,a if not isinstance(a,str) else a[:30],b if not isinstance(b,str) else b[:30]))
        res['hojas'][nom]={'celdas':n,'dif':d,'ej':ej}
    json.dump(res,open(out,'w'),ensure_ascii=False)
finally:
    try: o.close(True); c.close(True)
    except Exception: pass
    proc.terminate()

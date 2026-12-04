"""Costo de capital dinámico: se perturba la tasa libre de riesgo (+1 pp) en el original y en la candidata (con las entradas del original) y se exige
(a) que el valor por acción/costo de capital cambie y (b) que ambos libros cambien idénticamente en todas las hojas Damodaran."""
import sys, json, re; sys.path.insert(0,'/home/user/Modelo-JMR/scripts/plantillas')
import lo_util as lo
cand, orig, out = sys.argv[1:4]
proc, desk = lo.start()
def prep(d): d.IsIterationEnabled=True; d.IterationCount=1000; d.IterationEpsilon=1e-9
def snap(d, names):
    r={}
    for n in names:
        sh=d.Sheets.getByName(n); cur=sh.createCursor(); cur.gotoEndOfUsedArea(False)
        r[n]=sh.getCellRangeByPosition(0,0,cur.RangeAddress.EndColumn,cur.RangeAddress.EndRow).getDataArray()
    return r
try:
    o=lo.load(desk,orig); prep(o); o.calculateAll(); c=lo.load(desk,cand); prep(c)
    names=[n for n in o.Sheets.ElementNames if c.Sheets.hasByName(n)]
    for nom in names:  # igualar entradas (como en paridad)
        so=o.Sheets.getByName(nom); sc=c.Sheets.getByName(nom); cur=so.createCursor(); cur.gotoEndOfUsedArea(False)
        R=cur.RangeAddress.EndRow+1; C=cur.RangeAddress.EndColumn+1
        fo=so.getCellRangeByPosition(0,0,C-1,R-1).getFormulaArray(); fc=sc.getCellRangeByPosition(0,0,C-1,R-1).getFormulaArray(); vo=so.getCellRangeByPosition(0,0,C-1,R-1).getDataArray()
        for i in range(R):
            for j in range(C):
                if fo[i][j]!=fc[i][j]:
                    cell=sc.getCellByPosition(j,i); a=fo[i][j]
                    if str(a).startswith('='): cell.setFormula(a)
                    elif vo[i][j]=='': cell.clearContents(7|16)
                    elif isinstance(vo[i][j],(int,float)): cell.setValue(vo[i][j])
                    else: cell.setString(vo[i][j])
    if c.Sheets.hasByName('Options') and 'higrowth' in orig:
        oc=o.Sheets.getByName('Options').getCellByPosition(3,1); cc=c.Sheets.getByName('Options').getCellByPosition(3,1); f=cc.getFormula(); cc.setValue(oc.getValue()); c.calculateAll(); cc.setFormula(f)
    [c.calculateAll() for _ in range(6)]
    base_o=snap(o,names); base_c=snap(c,names)
    # localizar la tasa libre de riesgo en la hoja de entradas del original
    res={'celda':None}
    for nom in names:
        so=o.Sheets.getByName(nom); cur=so.createCursor(); cur.gotoEndOfUsedArea(False)
        d=so.getCellRangeByPosition(0,0,min(cur.RangeAddress.EndColumn,8),min(cur.RangeAddress.EndRow,80)).getDataArray()
        for i,row in enumerate(d):
            for j,v in enumerate(row):
                if isinstance(v,str) and re.search(r'risk[- ]?free rate|riskfree rate|government bond rate',v,re.I):
                    for k in range(j+1,min(j+5,len(row))):
                        if isinstance(row[k],(int,float)) and 0<row[k]<0.2 and not so.getCellByPosition(k,i).getFormula().startswith('='):
                            res['celda']=(nom,k,i,row[k]); break
                    if res['celda']: break
            if res['celda']: break
        if res['celda']: break
    if not res['celda']: res['error']='no se halló tasa libre de riesgo constante'
    else:
        nom,j,i,val=res['celda']
        for d in (o,c):
            sh=d.Sheets.getByName(nom); cell=sh.getCellByPosition(j,i)
            # en la candidata la celda puede ser fórmula JMR; tras igualar entradas es la del original
            cell.setValue(val+0.01)
            if 'higrowth' in orig: pass
            [d.calculateAll() for _ in range(6)]
        new_o=snap(o,names); new_c=snap(c,names)
        cam_o=cam_c=igual=0; ej=[]
        for n in names:
            for i2,(ra,rb,rc,rd) in enumerate(zip(base_o[n],new_o[n],base_c[n],new_c[n])):
                for j2,(a,b,x,y) in enumerate(zip(ra,rb,rc,rd)):
                    if isinstance(a,(int,float)) and isinstance(b,(int,float)) and abs(a-b)>1e-9: cam_o+=1
                    if isinstance(x,(int,float)) and isinstance(y,(int,float)) and abs(x-y)>1e-9: cam_c+=1
                    ok=(abs(b-y)<=1e-6*max(1,abs(b))) if isinstance(b,(int,float)) and isinstance(y,(int,float)) else b==y
                    if not ok and len(ej)<4: ej.append((n,i2+1,j2+1,b if not isinstance(b,str) else b[:20],y if not isinstance(y,str) else y[:20]))
                    if not ok: igual+=1
        res.update({'celdas_cambian_original':cam_o,'celdas_cambian_candidata':cam_c,'diferencias_post_perturbacion':igual,'ej':ej})
    json.dump(res,open(out,'w'),ensure_ascii=False)
finally:
    try: o.close(True); c.close(True)
    except Exception: pass
    proc.terminate()

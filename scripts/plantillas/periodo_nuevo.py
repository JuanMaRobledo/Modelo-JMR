"""El período nuevo (JMR Estados!D) debe llegar a Income/Balance/Cash Flow (columna C), a la hoja auxiliar y a JMR Flujos detalle (D)."""
import sys, re, json; sys.path.insert(0,'/home/user/Modelo-JMR/scripts/plantillas')
import lo_util as lo
res={}
proc,desk=lo.start()
try:
    for o in sys.argv[1:]:
        d=lo.load(desk,'opt/%s_fix.xlsx'%o); ok={}
        E=d.Sheets.getByName('JMR Estados')
        for hoja in ['Income Statement','Balance Sheet','Cash Flow Statement']:
            sh=d.Sheets.getByName(hoja); hit=None
            for r in range(2,40):
                f=sh.getCellByPosition(2,r).getFormula()  # C
                m=re.search(r"JMR Estados'?[.!]\$?D\$?(\d+)",f) if isinstance(f,str) else None
                if m and f.startswith('=IFERROR(IF(ISNUMBER') and 'Flujos' not in f: hit=(r,int(m.group(1))); break
            if not hit: ok[hoja]='sin fila'; continue
            r,er=hit; c=E.getCellByPosition(3,er-1); old=c.getFormula(); c.setValue(12345.5); d.calculateAll()
            v=sh.getCellByPosition(2,r).getValue(); vb=sh.getCellByPosition(1,r).getString(); vd=sh.getCellByPosition(3,r).getString()
            c.setString(old) if old else c.clearContents(7|16)
            ok[hoja]=(v==12345.5, 'B=%s D=%s'%(vb,vd))
        if d.Sheets.hasByName('JMR Flujos detalle'):
            sh=d.Sheets.getByName('JMR Flujos detalle'); ok['Flujos']=[sh.getCellByPosition(c,4).getFormula()[-6:] for c in (2,3,4)]
        res[o]=ok; d.close(True)
finally: proc.terminate()
json.dump(res,open('reg/test_col_nueva.json','w'),ensure_ascii=False)
for o,v in res.items(): print(o,v)

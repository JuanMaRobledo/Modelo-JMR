import subprocess, time, uno, os, sys
from com.sun.star.beans import PropertyValue
def pv(n,v):
    p=PropertyValue(); p.Name=n; p.Value=v; return p
def start():
    proc=subprocess.Popen(['soffice','--headless','--invisible','--norestore','--accept=socket,host=localhost,port=2002;urp;'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    ctx=uno.getComponentContext(); res=ctx.ServiceManager.createInstanceWithContext('com.sun.star.bridge.UnoUrlResolver',ctx)
    for _ in range(60):
        try: c=res.resolve('uno:socket,host=localhost,port=2002;urp;StarOffice.ComponentContext'); break
        except Exception: time.sleep(0.5)
    desk=c.ServiceManager.createInstanceWithContext('com.sun.star.frame.Desktop',c); return proc,desk
def load(desk,path):
    return desk.loadComponentFromURL('file://'+os.path.abspath(path),'_blank',0,(pv('Hidden',True),))
def save_xlsx(doc,path):
    doc.storeToURL('file://'+os.path.abspath(path),(pv('FilterName','Calc MS Excel 2007 XML'),))
def snapshot(doc,sheets):
    """valores calculados de las hojas dadas -> {hoja:{coord:valor}}"""
    out={}
    for s in sheets:
        sh=doc.Sheets.getByName(s); cur=sh.createCursor(); cur.gotoEndOfUsedArea(False)
        R=cur.RangeAddress.EndRow+1; C=cur.RangeAddress.EndColumn+1
        data=sh.getCellRangeByPosition(0,0,C-1,R-1).getDataArray(); d={}
        for i,row in enumerate(data):
            for j,v in enumerate(row):
                if v!='' : d[(i,j)]=v
        out[s]=d
    return out

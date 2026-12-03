import sys, re, json, openpyxl
from collections import defaultdict
wb=openpyxl.load_workbook(sys.argv[1]); names=[w.title for w in wb.worksheets]
pat=re.compile(r"(?:'((?:[^']|'')+)'|([A-Za-z0-9_\.]+))!")
g=defaultdict(lambda: defaultdict(int))
for ws in wb.worksheets:
    for r in ws.iter_rows():
        for c in r:
            v=c.value
            if isinstance(v,str) and v.startswith('=') and '!' in v:
                for m in pat.finditer(v):
                    t=(m.group(1) or m.group(2)).replace("''","'")
                    if t in names and t!=ws.title: g[ws.title][t]+=1
json.dump({k:dict(v) for k,v in g.items()},open(sys.argv[2],'w'),ensure_ascii=False,indent=1)

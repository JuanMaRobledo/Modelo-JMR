import sys, json, re, zipfile, openpyxl
def inv(path):
    wb = openpyxl.load_workbook(path)  # formulas
    z = zipfile.ZipFile(path)
    names = z.namelist()
    out = {"file": path.split('/')[-1], "tabs": []}
    for ws in wb.worksheets:
        f = sum(1 for r in ws.iter_rows() for c in r if isinstance(c.value,str) and c.value.startswith('='))
        n = sum(1 for r in ws.iter_rows() for c in r if c.value is not None)
        com = sum(1 for r in ws.iter_rows() for c in r if c.comment)
        dv = len(ws.data_validations.dataValidation) if ws.data_validations else 0
        out["tabs"].append(dict(name=ws.title, hidden=ws.sheet_state!='visible', dims=ws.dimensions, cells=n, formulas=f, comments=com, validations=dv, charts=len(ws._charts), images=len(ws._images), protected=bool(ws.protection.sheet)))
    out["definedNames"] = len(wb.defined_names)
    out["chartFiles"] = len([n for n in names if n.startswith('xl/charts/chart')])
    out["drawings"] = len([n for n in names if n.startswith('xl/drawings/drawing')])
    return out
if __name__=="__main__":
    json.dump(inv(sys.argv[1]), open(sys.argv[2],'w'), ensure_ascii=False, indent=1)

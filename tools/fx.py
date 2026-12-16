import openpyxl,sys,warnings,json,datetime
from openpyxl.worksheet.formula import ArrayFormula,DataTableFormula
warnings.filterwarnings('ignore')
wf=openpyxl.load_workbook(sys.argv[1])
wv=openpyxl.load_workbook(sys.argv[1],data_only=True)
EP=datetime.datetime(1899,12,30)
def ser(v):
    if isinstance(v,datetime.datetime): return (v-EP).total_seconds()/86400
    if isinstance(v,datetime.date): return (datetime.datetime(v.year,v.month,v.day)-EP).days
    if isinstance(v,datetime.time): return (v.hour*3600+v.minute*60+v.second)/86400
    return v
out=[]
for ws in wf.worksheets:
    wsv=wv[ws.title]
    cells=[];dates=[];cached={}
    for row in ws.iter_rows():
        for c in row:
            v=c.value
            if v is None: continue
            r,k=c.row-1,c.column-1
            cv=wsv.cell(c.row,c.column).value
            if isinstance(v,ArrayFormula): v=v.text
            elif isinstance(v,DataTableFormula): v=ser(cv)
            elif isinstance(v,str) and v.startswith('='): pass
            else: v=ser(v)
            if isinstance(v,str) and v.startswith('='):
                c2=ser(cv)
                cached[f"{r},{k}"]=c2
            cells.append([r,k,v])
            if c.is_date or isinstance(cv,(datetime.datetime,datetime.date)): dates.append([r,k])
    out.append({"name":ws.title,"cells":cells,"dates":dates,"cached":cached})
json.dump(out,open(sys.argv[2],'w'),ensure_ascii=False,default=str)
print(sum(len(s['cached']) for s in out),'formulas')

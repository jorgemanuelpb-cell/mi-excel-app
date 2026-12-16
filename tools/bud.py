import openpyxl,sys,warnings,json,datetime
warnings.filterwarnings('ignore')
wb=openpyxl.load_workbook(sys.argv[1],data_only=True)
ws=wb['Hoja9']
cols={}
for c in ws[1]:
    if isinstance(c.value,datetime.datetime) and c.value.year>=2027:
        cols[(c.value.year,c.value.month)]=c.column
lines=[]
def num(v): return float(v) if isinstance(v,(int,float)) else 0.0
for r in list(range(11,19))+list(range(20,33))+list(range(34,51)):
    name=ws.cell(r,3).value
    if not name: continue
    vals=[]
    for y in range(2027,2032):
        for m in range(1,13):
            if y<=2029: vals.append(num(ws.cell(r,cols[(y,m)]).value))
            else: vals.append(None)
    typ='ing' if r<=18 else 'gas'
    debt = 20<=r<=32
    # extend
    for i in range(36,60):
        m=i%12
        vals[i]= vals[35] if debt else vals[24+m]
    d={"n":name.strip(),"t":typ,"v":[round(x,2) for x in vals]}
    if debt:
        d["g"]="deuda"; b=ws.cell(r,2).value
        if isinstance(b,(int,float)): d["pend"]=b
    elif typ=='gas': d["g"]="corriente"
    lines.append(d)
json.dump({"start":ws['R10'].value,"lines":lines},open(sys.argv[2],"w"),ensure_ascii=False,separators=(",",":"))
for l in lines: print(l['t'],l['n'],sum(l['v'][:12]),sum(l['v'][48:]))
print(ws['R10'].value, ws['BE10'].value)

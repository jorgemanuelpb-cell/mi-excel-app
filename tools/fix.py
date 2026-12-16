import json,re,sys,os
W=os.environ['W']
from openpyxl.utils import column_index_from_string as ci, get_column_letter as cl
d=json.load(open(W+'/fx.json'))
R=r"((?:'[^']+'!|[A-Za-z0-9_]+!)?)(\$?)([A-Z]{1,3})(\$?)(\d+):(\$?)([A-Z]{1,3})(\$?)(\d+)"
pat=re.compile(r"(SUMIF|AVERAGEIF)\(\s*"+R+r"\s*,([^,()]+),\s*"+R+r"\s*\)")
n=0
def fix(m):
    global n
    g=m.groups()
    f=g[0]; a=g[1:10]; crit=g[10]; c=g[11:20]
    h=int(a[8])-int(a[4]); w=ci(a[6])-ci(a[2])
    h2=int(c[8])-int(c[4]); w2=ci(c[6])-ci(c[2])
    if h==h2 and w==w2: return m.group(0)
    n+=1
    er=int(c[4])+h; ec=cl(ci(c[2])+w)
    A=f"{a[0]}{a[1]}{a[2]}{a[3]}{a[4]}:{a[5]}{a[6]}{a[7]}{a[8]}"
    C=f"{c[0]}{c[1]}{c[2]}{c[3]}{c[4]}:{c[5]}{ec}{c[7]}{er}"
    return f"{f}({A},{crit},{C})"
for s in d:
    for cell in s['cells']:
        v=cell[2]
        if isinstance(v,str) and v.startswith('='):
            cell[2]=re.sub(r'\b(TRUE|FALSE)\b(?!\s*\()',r'\1()',pat.sub(fix,v))
json.dump(d,open(W+'/fx2.json','w'),ensure_ascii=False)
print('fixed',n)

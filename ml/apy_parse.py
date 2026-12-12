import re, sys, collections
from html.parser import HTMLParser
class P(HTMLParser):
    def __init__(s): super().__init__(); s.rows=[]; s.cur=None; s.cell=None
    def handle_starttag(s,t,a):
        if t=="tr": s.cur=[]
        elif t in("td","th") and s.cur is not None: s.cell=[]; a=dict(a); s.span=int(a.get("colspan") or 1); s.rs=int(a.get("rowspan") or 1)
    def handle_endtag(s,t):
        if t in("td","th") and s.cell is not None: s.cur.append(("".join(s.cell).strip(),s.span,s.rs)); s.cell=None
        elif t=="tr" and s.cur is not None: s.rows.append(s.cur); s.cur=None
    def handle_data(s,d):
        if s.cell is not None: s.cell.append(d)
def parse(path):
    src=open(path,encoding="utf-8",errors="ignore").read()
    src=re.sub(r"<!--.*?-->","",src,flags=re.S); src=re.sub(r"<pre>.*?</pre>","",src,flags=re.S)
    p=P(); p.feed(src); rows=p.rows
    crops=[]; [crops.extend([c]*sp) for c,sp,_ in rows[0][3:]]
    seas=[]; [seas.extend([c]*sp) for c,sp,_ in rows[1]]
    meas=[c for c,_,_ in rows[2]]
    out=[]; state=dist=None
    for r in rows[3:]:
        cells=[c for c,_,_ in r]
        if cells and re.match(r"\d+\.\s",cells[0]) and len(cells)>1 and re.match(r"\d+\.\s",cells[1]): state,dist=cells[0],cells[1]; cells=cells[2:]
        elif cells and re.match(r"\d+\.\s",cells[0]): dist=cells[0]; cells=cells[1:]
        if not cells or not re.match(r"\d{4}\s*-\s*\d{4}",cells[0]): continue
        yr=cells[0]; vals=cells[1:]
        for i in range(0,len(vals),3):
            k=i//3*3
            if k>=len(crops): break
            a,pr,y=(vals[i:i+3]+["","",""])[:3]
            f=lambda x: float(x.replace(",","")) if x.strip() else None
            out.append(dict(district=re.sub(r"^\d+\.\s*","",dist),year=yr.replace(" ",""),crop=crops[k],season=seas[k] if k<len(seas) else "",area=f(a),prod=f(pr),yld=f(y),unit=meas[k+2] if k+2<len(meas) else ""))
    return out
if __name__=="__main__":
    for path in sys.argv[1:]:
        d=parse(path); print("==",path,len(d),"records")
        print(" years",sorted({x["year"] for x in d})); print(" districts",len({x["district"] for x in d}))
        print(" crop/season",sorted(collections.Counter((x["crop"],x["season"]) for x in d).items())[:30])
        print(" units",collections.Counter(x["unit"] for x in d))
        m=[x for x in d if "ysore" in x["district"] or "ysuru" in x["district"]]; print(" mysuru sample",m[:4])

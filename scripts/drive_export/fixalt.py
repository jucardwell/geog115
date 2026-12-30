# Copies figure alt text to where Word and Google Docs read it, and fixes table widths.
import zipfile,re,sys,json,os
# usage: fixalt.py file.docx [alts.json]
f=sys.argv[1]; alts=json.load(open(sys.argv[2])) if len(sys.argv)>2 and os.path.exists(sys.argv[2]) else None
z=zipfile.ZipFile(f); items={n:z.read(n) for n in z.namelist()}; z.close()
s=items['word/document.xml'].decode()
i=[0]
def esc(t): return t.replace('&','&amp;').replace('"','&quot;').replace('<','&lt;').replace('>','&gt;')
def fix(m):
    d=m.group(0)
    a=None
    if alts is not None and i[0]<len(alts) and alts[i[0]]: a=esc(alts[i[0]])
    i[0]+=1
    if a is None:
        k=re.search(r'<wp:docPr [^>]*descr="([^"]*)"',d); a=k.group(1) if k else ''
    for tag in ('wp:docPr','pic:cNvPr'):
        d=re.sub(r'<'+tag+r' ([^>]*?)(/?)>',lambda k:'<'+tag+' '+re.sub(r'\s*descr="[^"]*"','',k.group(1)).rstrip()+f' descr="{a}" '+k.group(2)+'>',d,count=1)
    return d
s=re.sub(r'<w:drawing>.*?</w:drawing>',fix,s,flags=re.S)
if alts is not None and i[0]!=len(alts): print('WARN count',f,i[0],len(alts))
# Google Docs uses the grid widths as they are: stretch tables with set widths to the 6.5 inch text width,
# and keep each row on one page.
def grid(m):
    w=[int(x) for x in re.findall(r'w:w="(\d+)"',m.group(0))]
    return m.group(0) if not w or sum(w)<7000 else '<w:tblGrid>'+''.join(f'<w:gridCol w:w="{x*9360//sum(w)}" />' for x in w)+'</w:tblGrid>'
s=re.sub(r'<w:tblGrid>.*?</w:tblGrid>',grid,s,flags=re.S)
s=s.replace('<w:trPr>','<w:trPr><w:cantSplit />').replace('<w:tr><w:tc>','<w:tr><w:trPr><w:cantSplit /></w:trPr><w:tc>')
items['word/document.xml']=s.encode()
with zipfile.ZipFile(f,'w',zipfile.ZIP_DEFLATED) as z:
    for n,b in items.items(): z.writestr(n,b)

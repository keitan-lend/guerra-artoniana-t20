"""Extrai imagens do PDF da Guerra Artoniana (poppler + pillow).
Uso: python extract-images.py livro.pdf capitulos.json saida/
- pdfimages -list/-all (formato nativo; JPEG CMYK do PDF vem invertido: inverte antes de converter)
- descarta fundos de página (>1100x>1600), faixas (razão >8) e imagens <200 px
- imagem + smask seguinte (mesma página/tamanho) vira PNG/WebP com transparência -> tokens/ (recorte quadrado, máx. 400 px)
- demais vão para handouts/ (máx. 1600 px); agrupa por capítulo usando as páginas de capitulos.json
"""
import sys,subprocess,glob,json,hashlib,os,tempfile
from PIL import Image, ImageChops
pdf,capj,out=sys.argv[1:4]; ch=json.load(open(capj)); tmp=tempfile.mkdtemp()
lst=subprocess.run(['pdfimages','-list',pdf],capture_output=True,text=True).stdout.splitlines()[2:]
rows=[l.split() for l in lst]; n=int(subprocess.run(['pdfinfo',pdf],capture_output=True,text=True).stdout.split('Pages:')[1].split()[0])
items=[]
for a in range(1,n+1,100):
    b=min(a+99,n); subprocess.run(['pdfimages','-all','-f',str(a),'-l',str(b),pdf,f'{tmp}/p{a}'],check=True)
    rr=[r for r in rows if a<=int(r[0])<=b]; fs=sorted(glob.glob(f'{tmp}/p{a}-*'))
    items+=[(f,{'page':int(r[0]),'type':r[2],'w':int(r[3]),'h':int(r[4])}) for r,f in zip(rr,fs)]
def chap(p):
    for k,v in ch.items():
        if v['pdf'][0]<=p<=v['pdf'][1]: return k
    return 'geral'
def load(f):
    im=Image.open(f); return ImageChops.invert(im).convert('RGB') if im.mode=='CMYK' else im
seen=set(); cnt={}; idx=[]; i=0
while i<len(items):
    f,r=items[i]; i+=1
    if r['type']=='smask': continue
    w,h=r['w'],r['h']
    if (w>1100 and h>1600) or max(w,h)/min(w,h)>8 or w<200 or h<200: continue
    mk=None
    if i<len(items) and items[i][1]['type']=='smask' and (items[i][1]['w'],items[i][1]['h'],items[i][1]['page'])==(w,h,r['page']): mk=items[i][0]; i+=1
    hs=hashlib.md5(open(f,'rb').read()+(open(mk,'rb').read() if mk else b'')).hexdigest()
    if hs in seen: continue
    seen.add(hs); im=load(f); c=chap(r['page']); cnt[c]=cnt.get(c,0)+1
    if mk:
        a=Image.open(mk).convert('L').resize(im.size); x=im.convert('RGB'); x.putalpha(a); bb=a.point(lambda v:255 if v>8 else 0).getbbox()
        if not bb: continue
        x=x.crop(bb); s=max(x.size); q=Image.new('RGBA',(s,s),(0,0,0,0)); q.paste(x,((s-x.width)//2,(s-x.height)//2)); q.thumbnail((400,400)); kind,res='tokens',q
    else:
        res=im.convert('RGB'); res.thumbnail((1600,1600)); kind='handouts'
    d=f'{out}/aventura-{c}/{kind}'; os.makedirs(d,exist_ok=True); name=f'p{r["page"]:03d}-{cnt[c]:02d}.webp'; res.save(f'{d}/{name}','WEBP',quality=85)
    idx.append({'cap':c,'kind':kind,'file':f'aventura-{c}/{kind}/{name}','page':r['page']})
json.dump(idx,open(f'{out}/index.json','w'),indent=1); print(len(idx),'imagens')

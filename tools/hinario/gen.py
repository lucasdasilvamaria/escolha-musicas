import json,re,unicodedata
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
pdfmetrics.registerFont(TTFont('Mono','/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'))
pdfmetrics.registerFont(TTFont('MonoB','/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'))
pdfmetrics.registerFont(TTFont('Sans','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'))
pdfmetrics.registerFont(TTFont('SansB','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'))
H=json.load(open('hy.json'))
W,HH=595.276,841.89;M=36
ONE=r'[A-G][#b]?(?:-|m(?!a)|maj|M|dim|aug|sus|°|º|o|O|\+)?\d*\+?(?:[#b]\d+)*(?:\([^)]*\))?(?:/[A-G][#b]?-?)?'
CH=re.compile(r'^\(?(?:'+ONE+r')+\)?$')
def is_chord_line(l):
  t=re.sub(r'\(bis\)|[()]',' ',l).split()
  return bool(t) and all(CH.match(x) or x in('|','||','x2','2x','-','–','.',':','/','vez','2a','1a') for x in t)
def fix(l): return re.sub(r'([A-G][#b]?)-',r'\1m',l)
SMALL=set('de da do das dos e a o as os em no na nos nas ao aos à às com por pela pelo pelas pelos para pra um uma que se sem sob'.split())
def tcase(s):
  w=s.lower().split()
  return ' '.join(x if (i>0 and x in SMALL) else x[:1].upper()+x[1:] for i,x in enumerate(w))
def slug(s):
  s=unicodedata.normalize('NFD',s).encode('ascii','ignore').decode().lower()
  return re.sub(r'[^a-z0-9]+','-',s).strip('-')
def layout(lines):
  # options: 1 col, 2 cols split at blank line nearest middle
  top=HH-M-58; bot=M; avail=top-bot
  best=None
  opts=[[lines]]
  blanks=[i for i,l in enumerate(lines) if not l.strip()]
  if blanks:
    mid=len(lines)/2; b=min(blanks,key=lambda i:abs(i-mid)); opts.append([lines[:b],lines[b+1:]])
  for cols in opts:
    nc=len(cols); cw=(W-2*M-(nc-1)*18)/nc
    ml=max(max((len(l) for l in c),default=1) for c in cols); nl=max(len(c) for c in cols)
    s=min(cw/(ml*0.602), avail/(nl*1.2), 14)
    if best is None or s>best[0]+0.3: best=(s,cols,cw)
  return best
meta=[]
for k,h in H.items():
  num=k;title=tcase(h['t']);key=fix(h['k']) if h['k'] else ''
  lines=[(fix(l),True) if is_chord_line(l) else (l,False) for l in h['lines']]
  s,cols,cw=layout([l for l,_ in lines])
  idx=0;flag={}
  ch=[c for _,c in lines]
  sid='hnc-'+num.lower().replace('-a','a')+'-'+slug(title)
  c=canvas.Canvas(f'out/{sid}.pdf',pagesize=(W,HH));c.setTitle(f'HNC {num} – {title}')
  c.setFont('SansB',17);c.drawString(M,HH-M-16,f'HNC {num} – {title}')
  c.setFont('Sans',11);c.setFillColorRGB(.35,.35,.35)
  c.drawString(M,HH-M-34,('Tom: '+key if key else '')+(('   ·   '+h['c']) if h['c'] else '')+'   ·   Hinário Novo Cântico')
  y0=HH-M-58-s;pos=0
  for ci,col in enumerate(cols):
    x=M+ci*(cw+18);y=y0
    for l in col:
      isch=ch[pos] if pos<len(ch) else False;pos+=1
      if isch: c.setFont('MonoB',s);c.setFillColorRGB(.72,.13,.1)
      else: c.setFont('Mono',s);c.setFillColorRGB(0,0,0)
      c.drawString(x,y,l);y-=s*1.2
    pos+=1 if ci==0 and len(cols)>1 else 0
  c.save()
  meta.append({'id':sid,'title':f'HNC {num} – {title}','sub':'Hinário Novo Cântico','aliases':['hnc '+num,'hino '+num,h['t'].lower()],'n':num,'size':round(s,1)})
json.dump(meta,open('meta.json','w'),ensure_ascii=False)
print(len(meta),'min font',sorted(m['size'] for m in meta)[:8])

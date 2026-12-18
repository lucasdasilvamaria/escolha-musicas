from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
F='/usr/share/fonts/truetype/dejavu/'
for n,f in [('Mono','DejaVuSansMono.ttf'),('MonoB','DejaVuSansMono-Bold.ttf'),('Sans','DejaVuSans.ttf'),('SansB','DejaVuSans-Bold.ttf')]: pdfmetrics.registerFont(TTFont(n,F+f))
W,HH=595.276,841.89;M=36
def layout(lines):
  avail=HH-M-58-M
  texts=[l for l,_ in lines]
  opts=[[lines]]
  blanks=[i for i,(l,_) in enumerate(lines) if not l.strip()]
  if blanks:
    mid=len(lines)/2;b=min(blanks,key=lambda i:abs(i-mid));opts.append([lines[:b],lines[b+1:]])
  best=None
  for cols in opts:
    nc=len(cols);cw=(W-2*M-(nc-1)*18)/nc
    ml=max(max((len(l) for l,_ in c),default=1) for c in cols);nl=max(max(len(c) for c in cols),1)
    s=min(cw/(ml*0.602),avail/(nl*1.2),14)
    if best is None or s>best[0]+0.3: best=(s,cols,cw)
  return best
def render(path,title,info,lines):
  while lines and not lines[0][0].strip(): lines=lines[1:]
  while lines and not lines[-1][0].strip(): lines=lines[:-1]
  s,cols,cw=layout(lines)
  c=canvas.Canvas(path,pagesize=(W,HH));c.setTitle(title)
  c.setFont('SansB',17);c.drawString(M,HH-M-16,title)
  c.setFont('Sans',11);c.setFillColorRGB(.35,.35,.35);c.drawString(M,HH-M-34,info)
  y0=HH-M-58-s
  for ci,col in enumerate(cols):
    x=M+ci*(cw+18);y=y0
    for l,ch in col:
      if ch: c.setFont('MonoB',s);c.setFillColorRGB(.72,.13,.1)
      else: c.setFont('Mono',s);c.setFillColorRGB(0,0,0)
      c.drawString(x,y,l);y-=s*1.2
  c.save();return s

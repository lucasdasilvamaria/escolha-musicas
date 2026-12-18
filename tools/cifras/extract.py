import pdfplumber,re,statistics,json,sys
from common import *
def columns(chars,W):
  # find vertical gaps (no char covering) wider than 14pt, splitting text into columns
  chars=[c for c in chars if not c['text'].isspace()]
  cov=[0]*(int(W)+2)
  for c in chars:
    for x in range(int(c['x0']),int(c['x1'])+1):
      if 0<=x<len(cov): cov[x]=1
  xs=[i for i,v in enumerate(cov) if v]
  if not xs: return []
  lo,hi=xs[0],xs[-1];cuts=[];run=0
  for x in range(lo,hi+1):
    if not cov[x]: run+=1
    else:
      if run>=14: cuts.append(x-run//2)
      run=0
  # only keep cuts where both sides have substantial text (true columns, not chord gaps)
  good=[]
  bounds=[lo]+cuts+[hi+1]
  for cut in cuts:
    left=sum(1 for c in chars if c['x1']<=cut);right=len(chars)-left
    rows={}
    for c in chars:
      if c['x0']>=cut: rows.setdefault(round(c['bottom']),[]).append(c)
    starts=[];lyric=0
    for t,cs in rows.items():
      cs.sort(key=lambda c:c['x0']);txt=''.join(c['text'] for c in cs)
      starts.append(round(cs[0]['x0']))
      if len(cs)>6 and not is_chord_line(' '.join(re.findall(r'\S+',txt))) and sum(ch.islower() for ch in txt)>3: lyric+=1
    import collections
    mode=collections.Counter(starts).most_common(1)[0][1] if starts else 0
    crossing=0 if (lyric>=4 and mode>=3) else 99
    if left>40 and right>40 and crossing<=2: good.append(cut)
  return good
def lines_of(chars):
  chars=sorted(chars,key=lambda c:(round(c['bottom'],1),c['x0']))
  rows=[]
  for c in chars:
    if c['text'].isspace(): continue
    for r in rows:
      if abs(r['bot']-c['bottom'])<c['size']*0.3 and not any(o['x0']<c['x1']-0.5 and c['x0']<o['x1']-0.5 for o in r['cs'][-3:]): r['cs'].append(c);break
    else: rows.append({'top':c['top'],'bot':c['bottom'],'cs':[c]})
  rows.sort(key=lambda r:r['top'])
  # stray superscript/subscript fragments (e.g. 'e', 'o' printed off-baseline): merge into nearest row
  keep=[]
  for r in rows:
    t=''.join(c['text'] for c in r['cs'])
    if len(t)<=2 and t.isalpha() and t.islower():
      near=[k for k in rows if k is not r and len(''.join(c['text'] for c in k['cs']))>2 and abs(k['bot']-r['bot'])<r['cs'][0]['size']*0.8]
      if near:
        k=min(near,key=lambda k:abs(k['bot']-r['bot']));k['cs']+=r['cs'];continue
    keep.append(r)
  rows=keep
  out=[]
  for r in rows:
    cs=sorted(r['cs'],key=lambda c:c['x0'])
    size=statistics.median(c['size'] for c in cs)
    txt='';pos=[]
    prev=None
    for c in cs:
      if prev is not None and c['x0']-prev['x1']>size*0.18: txt+=' ';pos.append(prev['x1'])
      txt+=c['text'];pos.append(c['x0']);prev=c
    bold=sum('Bold' in c['fontname'] for c in cs)/len(cs)>.5
    out.append({'top':r['top'],'txt':txt,'pos':pos,'size':size,'x0':cs[0]['x0'],'bold':bold,'cw':statistics.median([c['x1']-c['x0'] for c in cs])})
  return out
def to_mono(rows):
  """convert rows (with x positions) to monospace strings, aligning chord rows to the lyric row below"""
  if not rows: return []
  base=min(r['x0'] for r in rows)
  lyr=[r for r in rows if not is_chord_line(r['txt'])]
  cw=statistics.median([r['size']*0.5 for r in lyr]) if lyr else rows[0]['size']*0.55
  res=[];prevtop=None;gaps=[]
  for i,r in enumerate(rows):
    if prevtop is not None: gaps.append(r['top']-prevtop)
    prevtop=r['top']
  lh=statistics.median(gaps) if gaps else 14
  prevtop=None
  for i,r in enumerate(rows):
    if prevtop is not None and r['top']-prevtop>lh*1.6: res.append(('',False))
    prevtop=r['top']
    ch=is_chord_line(r['txt'])
    if not ch:
      ind=round((r['x0']-base)/cw)
      res.append((' '*ind+r['txt'],False));continue
    nxt=rows[i+1] if i+1<len(rows) else None
    useL=nxt is not None and not is_chord_line(nxt['txt']) and nxt['top']-r['top']<lh*1.4
    toks=[]
    for m in re.finditer(r'\S+',r['txt']):
      x=r['pos'][m.start()]
      if useL:
        lind=round((nxt['x0']-base)/cw)
        # index of lyric char nearest to x
        P=nxt['pos'];j=min(range(len(P)),key=lambda k:abs(P[k]-x))
        if x>P[-1]+nxt['size']*0.6: col=lind+len(P)+round((x-P[-1])/cw)
        else: col=lind+j
      else: col=round((x-base)/cw)
      toks.append((col,m.group()))
    res.append((norm_chord_line(place(toks)),True))
  return res
def extract(path):
  pdf=pdfplumber.open(path);pg=pdf.pages[0]
  chars=[c for c in pg.chars]
  if not chars: return None
  cuts=columns(chars,pg.width)
  bounds=[-1]+cuts+[pg.width+1]
  cols=[]
  for a,b in zip(bounds,bounds[1:]):
    cs=[c for c in chars if a<=(c['x0']+c['x1'])/2<b]
    if cs: cols.append(lines_of(cs))
  return cols
if __name__=='__main__':
  cols=extract(sys.argv[1])
  print('cols',len(cols))
  for col in cols:
    for t,ch in to_mono(col): print(('C|' if ch else ' |')+t)
    print('-----')

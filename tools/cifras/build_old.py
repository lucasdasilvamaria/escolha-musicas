import json,re,sys,os
from common import *
from extract import extract,to_mono
from render import render
import unicodedata
SRC='/home/user/escolha-musicas/public/pdfs/';OUT='/tmp/rf/old/';os.makedirs(OUT,exist_ok=True)
n=lambda s:re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFD',s).encode('ascii','ignore').decode().lower())
songs=json.load(open('/home/user/escolha-musicas/public/songs.json'))
hymn_new=json.load(open('/tmp/hnc/meta.json'));newids={m['id'] for m in hymn_new}
rep={}
only=sys.argv[1:]
for s in songs:
  if s['id'] in newids: continue
  if only and s['id'] not in only: continue
  cols=extract(SRC+s['id']+'.pdf')
  if cols is None: rep[s['id']]='IMAGE';continue
  lines=[]
  for col in cols:
    if lines: lines.append(('',False))
    lines+=to_mono(col)
  key=''
  # drop header lines: title, artist, Tom
  out=[];head=True;tn=n(s['title'].split('–')[-1]);sn=n(s.get('sub',''))
  for i,(l,ch) in enumerate(lines):
    t=l.strip()
    m=re.match(r'^(?:\[?t\s*o?\s*m\]?\s*:?\s*)([A-G][#b]?m?-?)(?![\w#])(.*)$',t,re.I)
    if m and not key and not ch or (m and not key and i<6):
      key=minor(m.group(1));rest=m.group(2).strip()
      if rest and is_chord_line(rest): out.append((norm_chord_line(rest),True))
      continue
    if head and i<7 and t and not ch and ((len(n(t))>=4 and n(t) in tn) or (sn and sn in n(t) and len(n(t))<len(sn)+len(tn)+20) or n(t).startswith('composicao') or n(t)==tn or tn in n(t) and len(n(t))<len(tn)+12 or (sn and n(t)==sn) or n(t) in(n(s['title']),)):
      continue
    if t: head=False if ch or len(out)>0 else head
    out.append((l,ch))
  if not key:
    for l,ch in out:
      if ch:
        m=ONE_RE.search(l.split(':')[-1] if 'ntro' in l else l)
        if m: key=re.match(r'[A-G][#b]?m?',minor(m.group())).group();break
  info='   ·   '.join(x for x in [('Tom: '+key) if key else '',s.get('sub','')] if x)
  size=render(OUT+s['id']+'.pdf',s['title'],info,out)
  rep[s['id']]=round(size,1)
json.dump(rep,open('/tmp/rf/rep_old.json','w'),indent=0)
print(sorted(rep.items(),key=lambda x:(isinstance(x[1],str),x[1] if isinstance(x[1],float) else 0))[:12])

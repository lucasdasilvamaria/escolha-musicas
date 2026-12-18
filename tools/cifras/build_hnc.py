import json,re,os
from common import *
from render import render
H=json.load(open('/tmp/hnc/hy.json'));meta={m['n']:m for m in json.load(open('/tmp/hnc/meta.json'))}
os.makedirs('/tmp/rf/hnc',exist_ok=True);sizes={}
for k,h in H.items():
  m=meta[k];key=minor(h['k']) if h['k'] else ''
  lines=[(norm_chord_line(l),True) if is_chord_line(l) else (l,False) for l in h['lines']]
  info='   ·   '.join(x for x in ['Tom: '+key if key else '',h['c'],'Hinário Novo Cântico'] if x)
  sizes[m['id']]=render('/tmp/rf/hnc/'+m['id']+'.pdf',m['title'],info,lines)
print(len(sizes),sorted(sizes.values())[:3])

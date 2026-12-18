import sys,json
sys.path.insert(0,__file__.rsplit('/',1)[0])
from common import is_chord_line,norm_chord_line
import render
R='/home/user/escolha-musicas/public/'
jobs=[('infinitamente.txt','infinitamente-mais','Infinitamente Mais','G','Asaph Borba'),
      ('tetelestai.txt','tetelestai','Tetelestai','G','Diante do Trono'),
      ('poderoso.txt','poderoso-deus','Poderoso Deus','D','David Quinlan'),
      ('tudo-entregarei.txt','tudo-entregarei','Tudo Entregarei','C','')]
songs=json.load(open(R+'songs.json'))
for f,id,t,k,a in jobs:
  lines=[]
  for l in open('/tmp/rf/'+f) if False else open(__file__.rsplit('/',1)[0]+'/textos/'+f).read().rstrip().split('\n'):
    l=l.rstrip()
    if l and is_chord_line(l): lines.append((norm_chord_line(l),True))
    else: lines.append((l,False))
  s=render.render(R+'pdfs/'+id+'.pdf',t,'   ·   '.join(x for x in ['Tom: '+k,a] if x),lines)
  print(id,s,sum(c for _,c in lines))
  for x in songs:
    if x['id']==id and not x['sub']: x['sub']=a
json.dump(songs,open(R+'songs.json','w'),ensure_ascii=False,indent=1)

import re,json
txt=open('all.txt').read().replace('\f','\n').replace('196 GOZO, ESPLENDORES,\nVENTURAS. E 4/4','196 GOZO, ESPLENDORES, VENTURAS. E 4/4')
U="A-ZÀ-ÖØ-Þ"
hdr=re.compile(r'^\s*(\d{1,3}(?:-[A-Z])?)\s+(['+U+r'0-9]['+U+r'0-9 ,\'!?;:\-–()’]*?)\s*(\.)?(?:\s+([A-G][#b]?-?m?))?(?:\s+(\d{1,2}/\d{1,2}))?\s*,?(?:\s*\(\d+a Música\))?\s*$',re.M)
ms=[m for m in hdr.finditer(txt) if m.group(3) or (m.group(4) and m.group(5)) or (m.group(5))]
hy={}
for i,m in enumerate(ms):
  body=txt[m.end():ms[i+1].start() if i+1<len(ms) else len(txt)]
  lines=[l.rstrip() for l in body.split('\n')]
  ind=min((len(l)-len(l.lstrip()) for l in lines if l.strip()),default=0)
  lines=[l[ind:] for l in lines]
  out=[];blank=0
  for l in lines:
    if not l.strip(): blank+=1
    else:
      if blank and out: out.append('')
      blank=0; out.append(l)
  n=m.group(1)
  if n in hy: print('dup',n,m.group(2),'|',hy[n]['t'])
  hy[n]={'n':n,'t':m.group(2).strip(),'k':m.group(4) or '','c':m.group(5) or '','lines':out}
json.dump(hy,open('hy.json','w'),ensure_ascii=False)
nums=[int(re.match(r'\d+',k).group()) for k in hy]
print(len(hy),'max',max(nums),'missing',[n for n in range(1,max(nums)+1) if n not in nums])

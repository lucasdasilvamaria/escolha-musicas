import re,unicodedata
ONE=r'[A-G][#b]?(?:-|m(?!a)|maj|M|dim|aug|sus|°|º|o|O|\+)?\d*\+?(?:M|maj)?\d*(?:[#b]\d+)*(?:\([^)]*\))?(?:/[A-G][#b]?-?)?'
ONE_RE=re.compile(ONE)
CH=re.compile(r'^\(?(?:'+ONE+r')+\)?$')
LABEL=re.compile(r'^(\[[^\]]*\]|intro:?|introdução:?|final:?|ponte:?|refrão:?|coro:?|solo:?|tom:?|parte\s*\d*:?|interlúdio:?|\(?bis\)?|\d+x|x\d+|2a|1a|vez|[|/:.\-–()])$',re.I)
def clean(x):
  while x.startswith('(') and x.count('(')>x.count(')'): x=x[1:]
  while x.endswith(')') and x.count(')')>x.count('('): x=x[:-1]
  if x.startswith('(') and x.endswith(')') and x.count('(')==1: x=x[1:-1]
  return x
def is_chord_tok(x):
  x=clean(x);return bool(x) and bool(CH.match(x))
def is_chord_line(l):
  t=[clean(x) or '(' for x in re.sub(r'\[[^\]]*\]',' [x] ',l).replace(')(',') (').split()]
  ch=[x for x in t if is_chord_tok(x)]
  return bool(ch) and all(is_chord_tok(x) or LABEL.match(x) for x in t)
def split_glued(tok):
  """'CF' -> ['C','F'];  'C#F#' -> ['C#','F#'];  keeps 'D/F#','A4','Bm7'"""
  core=clean(tok)
  if not CH.match(core): return [tok]
  parts=[];i=0
  while i<len(core):
    m=ONE_RE.match(core,i)
    if not m or m.end()==i: return [tok]
    parts.append(core[i:m.end()]);i=m.end()
  if len(parts)==1: return [tok]
  if tok.startswith('('): parts[0]='('+parts[0]
  if tok.endswith(')'): parts[-1]+=')'
  return parts
def minor(t): return re.sub(r'([A-G][#b]?)-(?=[\d/ )]|$)',r'\1m',t)
def place(tokens):
  """tokens: list of (col,text). Returns line string with >=1 space between tokens."""
  out='';
  for col,t in sorted(tokens):
    col=max(col,len(out)+(1 if out else 0))
    out=out.ljust(col)+t
  return out
def norm_chord_line(l):
  toks=[(m.start(),m.group()) for m in re.finditer(r'\S+',l)]
  res=[]
  for col,t in toks:
    if LABEL.match(t) or not is_chord_tok(t): res.append((col,t));continue
    ps=split_glued(t)
    c=col
    for p in ps: res.append((c,minor(p)));c+=len(p)+1
  return place(res)
SMALL=set('de da do das dos e a o as os em no na nos nas ao aos à às com por pela pelo pelas pelos para pra um uma que se sem sob'.split())
def slug(s):
  s=unicodedata.normalize('NFD',s).encode('ascii','ignore').decode().lower()
  return re.sub(r'[^a-z0-9]+','-',s).strip('-')

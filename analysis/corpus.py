"""Load and check two external CSVs. Emit separate transfer problems."""
from pathlib import Path
from collections import defaultdict,Counter
from itertools import permutations
import csv,hashlib,sys,re,math
if len(sys.argv)!=3:raise SystemExit("Expected paths to both input CSVs")
def load(i,name,check):
    path=Path(sys.argv[i])
    if hashlib.sha256(path.read_bytes()).hexdigest()!=check:raise ValueError('Input checksum mismatch for '+name)
    with path.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
g=load(1,'inscriptions.csv','c22d39c3c2bda869c67fb01e7f2b4cdc64cc424405eafe89550d1702216b3429')
m=load(2,'im77.csv','385b82bd6a9629e0ab215af46db84ca0c9ec4f6044a2a2ea58a3c64121f26211')
def parse(s):
    if not re.fullmatch(r'\d{3}(-\d{3})*',s):return ()
    t=tuple(map(int,s.split('-')))
    return () if {0,999}.intersection(t) else t
def sign(t):return ' '.join(map(str,t))
def canonical(t):return min(t,t[::-1])
def objects(ed):
    # lists of sides, each side a list of lines, () is unusable
    data=defaultdict(lambda:defaultdict(dict))
    names={};sizes=defaultdict(set)
    if ed=='G':
        for a in g:
            k,side=a['id'].split('.')
            names[k]=a['cisi'] if a['cisi']!='-' else 'ICIT '+k
            sizes[k].add(a['sides'])
            s=a['text']
            if a['complete']=='Y' and s.startswith('+') and s.endswith('+'):
                lines=s[1:-1].split('/')
                data[k][side]=dict(enumerate(map(parse,lines),int(len(lines)>1)))
            else:data[k][side]={0:()}
    else:
        for a in m:
            if a['line']=='9' and not a['signs_clean']:continue
            k=a['text_no'];names[k]=k
            side=data[k][a['side']]
            j=int(a['line'])
            assert j not in side
            t=tuple(map(int,a['signs_clean'].split()))
            side[j]=t if not a['doubtful_positions'] and 0 not in t else ()
    def normalize(side):
        if set(side)=={0} or set(side)==set(range(1,len(side)+1)):
            return [side[j] for j in sorted(side)]
        return [()]
    return {k:([normalize(side) for side in v.values()],ed!='G' or sizes[k]=={str(len(v))}) for k,v in data.items()},names
def sort(t):return tuple(sorted(t))
def show(v):return ' | '.join(sign(t) for t in v)
def inventory(v):return sort(map(sort,v))
def pair(a,b):return (a,b) if a<=b else (b,a)
class Corpus:
    def __init__(self,ed):
        self.ed=ed
        self.data,self.names=objects(ed)
        self.meta={a['id'].split('.')[0]:a for a in g} if ed=='G' else {a['text_no']:a for a in m}
        self.site={k:a['site'] for k,a in self.meta.items()}
        self.cat={k:a['type' if ed=='G' else 'object_type'] for k,a in self.meta.items()}
        self.tabs={'TAB:I','TAB:B','TAB:C','miniature tablet','sealing','copper tablet'}
        self.open=700 if ed=='G' else 328
        self.single={};self.dual={};self.multiple={};self.lines=[]
        for k,(v,ok) in self.data.items():
            self.lines.extend((k,s[0]) for s in v if len(s)==1 and s[0])
            if not ok or not all(all(s) for s in v):continue
            if len(v)==1:
                if len(v[0])==1:self.single[k]=v[0][0]
                elif len(v[0])==2:self.multiple[k]=tuple(v[0])
            if len(v)==2 and all(len(s)==1 for s in v):self.dual[k]=tuple(s[0] for s in v)
    def labels(self,ks):return ' | '.join(sorted({self.names[k] for k in ks}))
def emit():
    for ed in ['G','IM']:
        c=Corpus(ed)
        city='Mohenjo-daro' if ed=='G' else 'Mohenjodaro'
        for site,source in [('Harappa',city),(city,'Harappa')]:
            train=set();alltrain=set();tests=defaultdict(list)
            for k,t in c.lines:
                if c.site[k] in ('Unknown','Other sites','West Asian finds'):continue
                if c.site[k]==site:
                    if 7<=len(t)<=11 and len(set(t))==len(t):tests[t].append(k)
                else:
                    alltrain.add(t)
                    if c.site[k]==source:train.add(t)
            exclude={sort(t[i:j]) for t in alltrain for i in range(len(t)) for j in range(i+7,min(len(t),i+11)+1)}
            tests={t:ks for t,ks in tests.items() if sort(t) not in exclude}
            yield ed,site,c,alltrain,train,tests
if __name__=='__main__':
    for ed,site,c,alltrain,train,tests in emit():
        print(ed,site,len(train),len(alltrain),len(tests))
        for v in [train,alltrain,tests]:
            for t in sorted(v):print(len(t),*t,*(sorted(tests[t],key=int)[:1] if v is tests else []))

"""Run from any directory with Python 3.9+ and C++17. No network calls."""
import subprocess,os,tempfile
from pathlib import Path
from corpus import *
from ranking import Train,solve
from paths import search
src=Path(__file__).resolve().parent
out=src.parent/'generated'
out.mkdir(exist_ok=True)
if not __debug__:raise SystemExit('Run without -O so verification is enabled')
def save(name,rows):
    with (out/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        w.writeheader();w.writerows(rows)
def read(path):
    with path.open(newline='') as f:return list(csv.DictReader(f))
def execute(name,tmp):
    print('Building and running',name,flush=True)
    binary=tmp/name
    subprocess.run([os.getenv('CXX','c++'),'-O3','-std=c++17',str(src/(name+'.cpp')),'-o',str(binary)],check=True)
    raw=tmp/(name+'.csv')
    trials=out/(name+'-trials.csv')
    with (tmp/'input').open() as r, raw.open('w') as p,trials.open('w') as q:
        stdout,stderr=(q,p) if name=='cities' else (p,q)
        subprocess.run([str(binary)],stdin=r,stdout=stdout,stderr=stderr,check=True)
    return read(raw),read(trials)
with tempfile.TemporaryDirectory() as td:
    tmp=Path(td)
    with (tmp/'input').open('w') as w:
        subprocess.run([sys.executable,'-B',str(src/'corpus.py'),*sys.argv[1:]],stdout=w,check=True)
    full,shuffle=execute('cities',tmp)
    cuts,cutshuffle=execute('pairs',tmp)
assert len(full)==len(cuts)==391
cases=[];controls=[];pred=[];demo=[]
for ed,site,c,alltrain,train,tests in emit():
    select=lambda v:[a for a in v if a['edition']==ed and a['site']==site]
    tab=select(full); restricted=select(cuts)
    assert len(tab)==len(restricted)==len(tests)
    adj=defaultdict(set)
    for u in train:
        for x,y in zip(u,u[1:]):adj[x].add(y)
    for (t,ks),a,b in zip(sorted(tests.items()),tab,restricted):
        assert min(ks,key=int)==a['base']==b['base'] and a['city']==b['city']
        bag=sort(t);ids=c.labels(ks)
        paths=search(bag,adj,False)
        info=dict(edition=ed,target=site,ids=ids,length=len(t))
        cases.append(dict(**info,exact=a['city'],no_ends=a['no_edges'],cut4=b['cut4'],cut3=b['cut3'],
                          paths=len(paths),path_correct=int(t in paths),critical_deletions=a['deleted'] if len(t)>=9 and int(a['city']) else ''))
        for name,k in [('city',99),('cut4',4),('cut3',3)]:
            tr=train if name=='city' else {u for u in train if len(set(bag).intersection(u))<k}
            model=Train(tr)
            scores=model.score(bag)
            z=solve(bag,scores,'full',model)
            assert int(z['top']==sign(t) and z['ties']==1)==int(b[name])
            pred.append(dict(**info,rule=name,train=len(tr),order=sign(t),winner=z['top'],ties=z['ties']))
            if name=='city' and ed=='G' and ids=='H-39':
                assert len(paths)==1 and t not in paths and not a['loss_indexes']
                for x in (0,)+bag:
                    for y in (0,)+bag:
                        if x!=y:demo.append(dict(start=x,end=y,count=model.b[x,y],weight=scores[x,y]))
    for rule,v,key in [('city',shuffle,'city'),('cut3',cutshuffle,'cut3')]:
        hits=sum(int(a[key]) for a in restricted)
        for mode in [1,2,3]:
            vals=[int(a['hit']) for a in select(v) if int(a['mode'])==mode]
            assert len(vals)==999
            controls.append(dict(edition=ed,target=site,rule=rule,mode=mode,train=len(train) if rule=='city' else 'varies',
                cases=len(tab),exact=hits,mean=round(sum(vals)/len(vals),3),maximum=max(vals),at_least=sum(x>=hits for x in vals)))
save('predictions.csv',pred)
for name,v in [('cases.csv',cases),('controls.csv',controls),('h39.csv',demo)]:
    save(name,v)
    ref=src.parent/'results'/name
    if ref.exists():
        x,y=read(ref),read(out/name)
        for u,w in zip(x,y):
            for field in u:
                if name=='controls.csv' and field in ('mean','maximum','at_least'):continue
                assert u[field]==w[field], (name,field,u,w)
        assert len(x)==len(y)
        if x!=y:print('Shuffle differences, compare your standard library with the reference run.')
print('Verified',len(pred),'exact-hit decisions using a second solver. See',out)

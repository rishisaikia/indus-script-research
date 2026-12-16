"""Exact optimisation and ties for sorted inputs."""
from functools import lru_cache
from corpus import *
def ways(t):
    return math.factorial(len(t))//math.prod(math.factorial(q) for q in Counter(t).values())
def bucket(i,n):
    return 0 if i==0 else 4 if i==n-1 else 1+int((i-1)*3/(n-2))
class Train:
    def __init__(self,ss):
        self.b=Counter();self.freq=Counter();self.pos=Counter()
        self.total=0
        for t in ss:self.add(t,1)
    def add(self,t,step):
        self.total+=step*(len(t)+1)
        for i,(a,b) in enumerate(zip((0,)+t,t+(0,))):
            self.b[a,b]+=step;self.freq[b]+=step
            if b:self.pos[b,bucket(i,len(t))]+=step
    def score(self,bag):
        # Unigram smoothing, prior mass 1, vocabulary fixed at 1000 including boundary.
        def w(a,b):return round(1e8*math.log1p(self.b[a,b]*(self.total+1000)/(self.freq[b]+1)))
        return {(a,b):w(a,b) for a in (0,)+bag for b in (0,)+bag}
def solve(t,M,method,model):
    n=len(t)
    orig=t
    if method=='middle':
        start,end=t[0],t[-1]; t=t[1:-1]
    else:start=end=0
    u=sort(set(t));indices=tuple(t.count(a) for a in u)
    def edge(a,b,i):
        if method=='position':
            return round(1e8*math.log(1+model.pos[b,bucket(i,n)])) if b else 0
        if method=='boundaries' and a and b:return 0
        if method=='within' and (not a or not b):return 0
        return M[a,b]
    @lru_cache(None)
    def dp(counts,last,i):
        if i==len(t):return edge(last,end,i),1,()
        high=-1;ties=0
        for j,x in enumerate(u):
            if not counts[j]:continue
            rem=counts[:j]+(counts[j]-1,)+counts[j+1:]
            score,k,rest=dp(rem,x if method not in ('position','boundaries') or i==len(t)-1 else -1,i+1)
            score+=edge(last,x,i)
            if score>high:high=score;ties=k;best=(x,)+rest
            elif score==high:ties+=k
        return high,ties,best
    high,ties,best=dp(indices,start,0);dp.cache_clear()
    actual=sum(edge(a,b,i) for i,(a,b) in enumerate(zip((start,)+t,t+(end,))))
    assert high>=actual
    return dict(options=ways(t),unique=int(high==actual and ties==1),credit=int(high==actual)/ties,ties=ties,top=sign((start,)+best+(end,) if start else best),
        loss=round((high-actual)/1e8,6))

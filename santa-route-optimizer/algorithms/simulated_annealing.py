import itertools
import math,random,time
from .common import length
from .nearest_neighbor import nearest

def anneal(d,emit=lambda *a:None,seed=1,t0=2000.0,t1=1.0,iterations=300000,budget=None,**_):
    """Geometric cooling; 2-opt neighbour; accept worse moves with probability exp(-Δ/T)."""
    rng=random.Random(seed); D=d.tolist(); t=nearest(d)[0]; n=len(t)
    cur=best=length(d,t); bt=t[:]
    if n<4: return t,0
    start,frac=time.perf_counter(),0.0
    for k in itertools.count():
        if budget and k%500==0: frac=(time.perf_counter()-start)/budget
        if not budget: frac=k/iterations
        if frac>=1: break
        T=t0*(t1/t0)**frac
        i,j=sorted(rng.sample(range(1,n),2))
        a,b,c,e=t[i-1],t[i],t[j],t[(j+1)%n]
        delta=D[a][c]+D[b][e]-D[a][b]-D[c][e]
        if delta<0 or rng.random()<math.exp(-delta/T):
            t[i:j+1]=t[i:j+1][::-1]; cur+=delta
            if cur<best-1e-9: best,bt=cur,t[:]
        if k%5000==0: emit(k,t,best)
    return bt,k

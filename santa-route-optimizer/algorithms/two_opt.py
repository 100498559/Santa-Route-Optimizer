import numpy as np
from .nearest_neighbor import nearest

def two_opt(d,emit=lambda *a:None,start=None,max_iter=10000,**_):
    """Replace edges (a,b),(c,e) with (a,c),(b,e) while that shortens the tour."""
    t=np.array(start or nearest(d)[0]); n=len(t); k=0
    while k<max_iter:
        best=(-1e-9,0,0)
        for i in range(n-2):
            c,e=t[i+2:],np.append(t[i+3:],t[0])
            delta=d[t[i],c]+d[t[i+1],e]-d[t[i],t[i+1]]-d[c,e]
            j=int(delta.argmin())
            if delta[j]<best[0]: best=(delta[j],i+1,i+2+j)
        if best[1]==0: break
        _,i,j=best; t[i:j+1]=t[i:j+1][::-1].copy(); k+=1; emit(k,t.tolist())
    return t.tolist(),k

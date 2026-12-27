import random,time,itertools
from .common import length
from .nearest_neighbor import nearest

def genetic(d,emit=lambda *a:None,seed=1,population=120,generations=600,mutation=0.3,elite=4,budget=None,**_):
    """Order crossover, tournament selection, inversion mutation, elitism. One member is seeded with NN."""
    rng=random.Random(seed); n=len(d); base=list(range(1,n))
    pop=[nearest(d)[0][1:]]+[rng.sample(base,len(base)) for _ in range(population-1)]
    cost=lambda g:length(d,[0]+g)
    pop.sort(key=cost)
    start,gen=time.perf_counter(),0
    while (time.perf_counter()-start<budget) if budget else gen<generations:
        gen+=1
        scored=pop  # sorted, so a smaller index is fitter
        pick=lambda:scored[min(rng.sample(range(population),4))]
        kids=pop[:elite]
        while len(kids)<population:
            a,b=pick(),pick()
            i,j=sorted(rng.sample(range(len(base)+1),2)); mid=a[i:j]; used=set(mid)
            rest=[x for x in b if x not in used]; child=rest[:i]+mid+rest[i:]
            if rng.random()<mutation and len(base)>1:
                i,j=sorted(rng.sample(range(len(base)),2)); child[i:j+1]=child[i:j+1][::-1]
            kids.append(child)
        pop=sorted(kids,key=cost)
        if gen%5==0 or gen==generations: emit(gen,[0]+pop[0])
    return [0]+pop[0],gen

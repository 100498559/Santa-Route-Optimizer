import sys
"""TSP engine. Node 0 is the North Pole (depot). A tour is a permutation starting at 0; the return leg is implicit."""
import csv, math, time, random
from itertools import combinations
from pathlib import Path
import numpy as np
from algorithms.common import length
from algorithms.nearest_neighbor import nearest
from algorithms.two_opt import two_opt
from algorithms.simulated_annealing import anneal
from algorithms.genetic_algorithm import genetic
from algorithms.ortools_solver import ortools

R=6371.0088  # mean Earth radius, km
POLE={"country":"","capital":"North Pole","lat":90.0,"lon":0.0,"iso":"POLE","continent":"","source":"definition"}

def load():
    with open(Path(__file__).with_name("capitals.csv"),encoding="utf-8") as f:
        rows=[{**r,"lat":float(r["lat"]),"lon":float(r["lon"])} for r in csv.DictReader(f)]
    assert all(abs(r["lat"])<=90 and abs(r["lon"])<=180 for r in rows), "bad coordinate"
    assert len({r["iso"] for r in rows})==len(rows), "duplicate country"
    return rows

def matrix(cities):
    """Haversine: d = 2R asin(sqrt(sin²(Δφ/2) + cosφ1 cosφ2 sin²(Δλ/2)))."""
    p,l=np.radians([[c["lat"],c["lon"]] for c in cities]).T
    a=np.sin((p[:,None]-p)/2)**2+np.cos(p)[:,None]*np.cos(p)*np.sin((l[:,None]-l)/2)**2
    d=2*R*np.arcsin(np.sqrt(np.clip(a,0,1))); np.fill_diagonal(d,0); return d







def held_karp(d):
    """Exact O(n² 2ⁿ) optimum, for n <= 13."""
    n=len(d); assert 3<=n<=13
    C={(1<<j,j):d[0,j] for j in range(1,n)}
    for size in range(2,n):
        for s in combinations(range(1,n),size):
            bits=sum(1<<x for x in s)
            for j in s: C[bits,j]=min(C[bits^(1<<j),k]+d[k,j] for k in s if k!=j)
    full=(1<<n)-2
    return float(min(C[full,j]+d[j,0] for j in range(1,n)))

ALGORITHMS={"nearest":nearest,"2opt":two_opt,"annealing":anneal,"genetic":genetic,"ortools":ortools}

def solve(name,d,emit=lambda *a:None,**kw):
    start=time.perf_counter(); t,it=ALGORITHMS[name](d,emit=emit,**kw)
    assert t[0]==0 and sorted(t)==list(range(len(d))), "invalid tour"
    return {"algorithm":name,"tour":t,"km":length(d,t),"iterations":it,"seconds":time.perf_counter()-start}

def benchmark(d,trials=10,time_limit=2,mode="time",repeats=3):
    """mode "time": annealing and genetic get time_limit seconds. mode "fixed": default iteration counts,
    reproducible by seed. OR-Tools always stops at time_limit. Non-seeded methods repeat only to time them."""
    base=solve("nearest",d)["km"]
    for name in ALGORITHMS:
        seeded=name in ("annealing","genetic")
        seeds=list(range(1,trials+1)) if seeded else [1]*repeats
        runs=[solve(name,d,seed=s,time_limit=time_limit,budget=time_limit if mode=="time" else None) for s in seeds]
        km=np.array([r["km"] for r in runs])
        yield {"algorithm":name,"seeded":seeded,"runs_count":len(runs),"best":float(km.min()),"mean":float(km.mean()),
               "median":float(np.median(km)),"worst":float(km.max()),"std":float(km.std()),
               "seconds":float(np.mean([r["seconds"] for r in runs])),"gain_pct":float(100*(base-km.mean())/base),
               "identical":bool(np.ptp(km)<1e-6),"runs":km.tolist(),"mode":mode,"budget":time_limit}

if __name__=="__main__":
    rows=list(benchmark(matrix([POLE]+load()),mode=(sys.argv[1:] or ["time"])[0]))
    with open(f"results/benchmark_{rows[0]['mode']}.csv","w",newline="") as f:
        w=csv.DictWriter(f,rows[0]); w.writeheader(); w.writerows(rows)
    for r in rows: print(f'{r["algorithm"]:10} best {r["best"]:9.0f} mean {r["mean"]:9.0f} std {r["std"]:6.0f} km  {r["seconds"]:6.2f}s  {r["gain_pct"]:5.1f}%')

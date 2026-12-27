import numpy as np
from ortools.constraint_solver import pywrapcp, routing_enums_pb2

def ortools(d,emit=lambda *a:None,time_limit=10,**_):
    """Guided Local Search. A strong heuristic; it does not prove optimality."""
    n=len(d)
    if n<4: return list(range(n)),0
    m=pywrapcp.RoutingIndexManager(n,1,0); r=pywrapcp.RoutingModel(m)
    D=np.rint(d*1000).astype(int).tolist()  # integer metres
    cb=r.RegisterTransitCallback(lambda i,j:D[m.IndexToNode(i)][m.IndexToNode(j)])
    r.SetArcCostEvaluatorOfAllVehicles(cb)
    def walk(nxt):
        i,t=r.Start(0),[]
        while not r.IsEnd(i): t.append(m.IndexToNode(i)); i=nxt(r.NextVar(i))
        return t
    count=[0]
    def found():
        count[0]+=1; emit(count[0],walk(lambda v:v.Value()))
    r.AddAtSolutionCallback(found)
    p=pywrapcp.DefaultRoutingSearchParameters()
    p.first_solution_strategy=routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
    p.local_search_metaheuristic=routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
    p.time_limit.FromMilliseconds(int(time_limit*1000))
    s=r.SolveWithParameters(p)
    if s is None: raise RuntimeError("OR-Tools found no solution")
    return walk(s.Value),count[0]

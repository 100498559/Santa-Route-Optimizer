"""Runs a computation in its own process, so Stop can kill it even inside native OR-Tools code."""
import engine

def run(q,kind,args):
    try:
        if kind=="solve":
            nodes,algorithm,options=args; d=engine.matrix(nodes)
            emit=lambda k,t,best=None:q.put({"iteration":k,"tour":list(t),"km":engine.length(d,list(t)),"best":best})
            r=engine.solve(algorithm,d,emit,**options); t=r["tour"]
            q.put({**r,"done":True,"legs":[float(d[a,b]) for a,b in zip(t,t[1:]+[0])]})
        else:
            for row in engine.benchmark(engine.matrix([engine.POLE]+engine.load()),**args): q.put(row)
            q.put({"done":True})
    except Exception:
        import logging; logging.exception("optimization failed")
        q.put({"error":"The optimization failed. See the server log.","done":True})

import numpy as np, pytest
from fastapi.testclient import TestClient
import engine, main

CITIES=engine.load()
SMALL=engine.matrix([engine.POLE]+CITIES[::22])
FAST={"iterations":20000,"generations":100,"time_limit":1}

def test_data_and_matrix():
    d=engine.matrix([engine.POLE]+CITIES)
    assert len(CITIES)==195 and np.allclose(d,d.T) and (d>=0).all() and not d.diagonal().any()

def test_haversine_quarter_meridian():
    d=engine.matrix([engine.POLE,{"lat":0,"lon":0}])
    assert d[0,1]==pytest.approx(engine.R*np.pi/2)

@pytest.mark.parametrize("name",engine.ALGORITHMS)
def test_algorithm(name):
    a=engine.solve(name,SMALL,**FAST); best=engine.held_karp(SMALL)
    assert a["km"]>=best-1e-6 and a["km"]==pytest.approx(engine.length(SMALL,a["tour"]))
    if name!="ortools": assert a["tour"]==engine.solve(name,SMALL,**FAST)["tour"]

def test_two_opt_never_worse():
    d=engine.matrix([engine.POLE]+CITIES)
    assert engine.solve("2opt",d)["km"]<=engine.solve("nearest",d)["km"]

def test_api():
    c=TestClient(main.app)
    assert len(c.get("/api/cities").json())==195
    assert '"done": true' in c.get("/api/solve?algorithm=2opt&continents=Europe").text
    assert c.get("/api/solve?algorithm=nope").status_code==422

def test_budget_and_benchmark():
    rows=list(engine.benchmark(SMALL,trials=2,time_limit=0.3,repeats=2))
    assert [r["algorithm"] for r in rows]==list(engine.ALGORITHMS)
    assert all(r["best"]<=r["mean"]+1e-6<=r["worst"]+2e-6 for r in rows)

def test_exclude_and_benchmark_api():
    c=TestClient(main.app)
    assert '"France"' not in c.get("/api/solve?algorithm=nearest&exclude=FR").text
    assert '"done": true' in c.get("/api/benchmark?trials=1&time_limit=0.2&repeats=1").text

def test_pole_code_is_unique():
    assert engine.POLE["iso"] not in {c["iso"] for c in CITIES}

def test_cancel_kills_worker():
    import asyncio, multiprocessing
    class Gone:
        async def is_disconnected(self): return False
    async def go():
        g=main.stream(Gone(),"solve",([engine.POLE]+CITIES,"ortools",{"time_limit":60}))
        await g.__anext__(); assert multiprocessing.active_children()
        await g.aclose()
    asyncio.run(go()); assert not multiprocessing.active_children()

def test_leg_sum_and_bad_input():
    c=TestClient(main.app)
    import json
    last=json.loads(c.get("/api/solve?algorithm=2opt&continents=Europe").text.strip().split("data: ")[-1])
    assert sum(last["legs"])==pytest.approx(last["km"])
    assert c.get("/api/solve?exclude=ZZ").status_code==422
    assert c.get("/api/source/x").status_code==404

def test_health_and_capacity(monkeypatch):
    c=TestClient(main.app)
    assert c.get("/api/health").json()=={"status":"ok","destinations":195}
    monkeypatch.setattr(main,"MAX_JOBS",1); monkeypatch.setattr(main,"active",1)
    assert "busy" in c.get("/api/solve?algorithm=nearest").text
    assert main.active==1

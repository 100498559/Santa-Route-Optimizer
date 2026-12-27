import asyncio, json, multiprocessing, os, queue, time
from pathlib import Path
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, PlainTextResponse, StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import engine, worker

app=FastAPI(title="Santa Route Optimizer")
ROOT=Path(__file__).parent; CITIES=engine.load(); MP=multiprocessing.get_context("spawn")
SOURCES={"nearest":"nearest_neighbor","2opt":"two_opt","annealing":"simulated_annealing","genetic":"genetic_algorithm","ortools":"ortools_solver"}

# Hosting settings. All are off by default, so local use is unchanged.
ORIGINS=[o.strip().rstrip("/") for o in os.getenv("ALLOWED_ORIGINS","").split(",") if o.strip()]
if ORIGINS: app.add_middleware(CORSMiddleware,allow_origins=ORIGINS,allow_methods=["GET"])
MAX_JOBS=int(os.getenv("MAX_JOBS","0")); JOB_TIMEOUT=float(os.getenv("JOB_TIMEOUT","0")); active=0

@app.get("/api/health")
def health(): return {"status":"ok","destinations":len(CITIES)}

def failure(message): return f"data: {json.dumps({'error':message,'done':True})}\n\n"

async def stream(request,kind,args,first=None):
    """Server-sent events from a child process; the child is killed when the client goes away."""
    global active
    if MAX_JOBS and active>=MAX_JOBS:
        yield failure("The demo is busy with another visitor's calculation. Please try again in a minute."); return
    active+=1; p=None
    try:
        q=MP.Queue(); p=MP.Process(target=worker.run,args=(q,kind,args),daemon=True); p.start()
        began=beat=time.monotonic()
        if first: yield f"data: {json.dumps(first)}\n\n"
        while not await request.is_disconnected():
            if JOB_TIMEOUT and time.monotonic()-began>JOB_TIMEOUT:
                yield failure("This run passed the demo's time limit. Try smaller settings."); break
            alive=p.is_alive()
            try: m=q.get_nowait()
            except queue.Empty:
                if not alive: yield failure("The worker stopped unexpectedly."); break
                if time.monotonic()-beat>15: beat=time.monotonic(); yield ": keep-alive\n\n"
                await asyncio.sleep(0.02); continue
            yield f"data: {json.dumps(m)}\n\n"
            if m.get("done"): break
    finally:
        active-=1
        if p:
            if p.is_alive(): p.kill()
            p.join(2)

def sse(gen): return StreamingResponse(gen,media_type="text/event-stream",headers={"Cache-Control":"no-cache","X-Accel-Buffering":"no"})

@app.get("/")
def home():
    built=ROOT/"frontend/dist/index.html"
    return FileResponse(built if built.exists() else ROOT/"index.html")

@app.get("/api/cities")
def cities(): return CITIES

@app.get("/api/source/{name}",response_class=PlainTextResponse)
def source(name:str):
    if name not in SOURCES: raise HTTPException(404,"unknown algorithm")
    return (ROOT/"algorithms"/f"{SOURCES[name]}.py").read_text(encoding="utf-8")

@app.get("/api/solve")
def solve(request:Request,algorithm:str="ortools",continents:str="",seed:int=1,time_limit:float=10,
          exclude:str="",iterations:int=300000,generations:int=600,population:int=120):
    if algorithm not in engine.ALGORITHMS or not 0<time_limit<=120 or not 1<=iterations<=5_000_000 or not 1<=generations<=10000 or not 8<=population<=1000:
        raise HTTPException(422,"bad parameters")
    wanted=set(filter(None,continents.split(","))); skip=set(filter(None,exclude.split(",")))
    if wanted-{c["continent"] for c in CITIES} or skip-{c["iso"] for c in CITIES}: raise HTTPException(422,"unknown continent or country code")
    nodes=[engine.POLE]+[c for c in CITIES if (not wanted or c["continent"] in wanted) and c["iso"] not in skip]
    if len(nodes)<3: raise HTTPException(422,"select at least two capitals")
    baseline=engine.solve("nearest",engine.matrix(nodes))["km"]
    options=dict(seed=seed,time_limit=time_limit,iterations=iterations,generations=generations,population=population)
    return sse(stream(request,"solve",(nodes,algorithm,options),{"nodes":nodes,"baseline":baseline}))

@app.get("/api/benchmark")
def bench(request:Request,trials:int=10,time_limit:float=2,mode:str="time",repeats:int=3):
    if not 1<=trials<=30 or not 0<time_limit<=30 or mode not in ("time","fixed") or not 1<=repeats<=10: raise HTTPException(422,"bad parameters")
    return sse(stream(request,"bench",dict(trials=trials,time_limit=time_limit,mode=mode,repeats=repeats)))

if (ROOT/"frontend/dist").exists(): app.mount("/",StaticFiles(directory=ROOT/"frontend/dist"))

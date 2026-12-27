# Santa Claus Global Route Optimizer
A travelling salesman solver and globe dashboard: from the North Pole through 195 capitals and back.

**Features:** five algorithms with live progress and real cancellation, seeded benchmarks with CSV export,
animated globe, itinerary, destination filters, lessons with the actual Python source.

**Stack:** Python 3.12, FastAPI, NumPy, OR-Tools; React, TypeScript, Vite, MapLibre GL, Recharts.

## Windows: the easy way
1. Install **Python 3.12, 64-bit** from https://www.python.org/downloads/windows/ (tick "Add python.exe to PATH").
   Newer 3.12 releases may have no installer on that site; pick the latest 3.12 that offers one.
2. Right-click the ZIP, choose **Extract All**, and open the folder that contains `START.bat`.
3. Double-click **START.bat**. The first launch downloads components (internet needed, several minutes).
   Your browser then opens by itself. Keep the black window open while you use the app.

Later, just double-click **START.bat**. To stop, close the window or double-click **STOP.bat**.

| Problem | What to do |
|---|---|
| "Python 3.12 was not found" | Install it as in step 1, then try again. |
| Installation failed | Check the internet connection and run **SETUP.bat**. |
| Windows shows a security warning | If you trust where you got the files, choose More info, then Run anyway. |
| Address ends in 8001 or higher | Port 8000 was busy; this is normal. |
| Page does not load, or other errors | Run **STOP.bat**, then **START.bat**; see the `logs` folder. |
| Moved the folder and it fails | Run **SETUP.bat** to repair the environment. |

The batch files have not been run on a real Windows computer yet.

## Run manually (developers)
    docker compose up --build            # http://127.0.0.1:8000 (Docker setup is UNTESTED)
Without Docker (the frontend is prebuilt in the release ZIP):

    python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    uvicorn main:app                     # http://127.0.0.1:8000
Frontend (Node 20+): `cd frontend && npm ci && npm run build`, or `npm run dev` with the backend running.

## Test
    pytest -q
    cd frontend && npm ci && npm test && npm run build && cd ..
    pip install playwright && playwright install chromium
    python e2e.py                        # with the server running

## Architecture
`algorithms/` one module each; `engine.py` data, distances, benchmark; `main.py` API; `worker.py` runs each
computation in a child process that Stop (a closed event stream) kills; `frontend/` React; `results/` benchmarks;
`docs/` screenshots. API: `/api/cities`, `/api/solve`, `/api/benchmark`, `/api/source/{name}`, schema at `/docs`.

## Data
193 UN members, Vatican City and Palestine. Coordinates: Natural Earth 10m populated places (Yaren: GeoNames).
Status list: mledoze/countries. Map: Natural Earth 110m. Rebuild with `python build_data.py`.
Cross-check against GeoNames: 179 agree within 25 km, 15 could not be name-matched, 1 differs:
Equatorial Guinea uses Malabo, not Ciudad de la Paz, which the coordinate source lacks.
Countries with several capitals use the first one listed; disputed or split cases (e.g. Jerusalem/Ramallah,
South Africa, Bolivia) are a modelling choice, not a political statement. See capitals.csv.

## Model
Haversine, R = 6371.0088 km; symmetric matrix, zero diagonal. Not real flight paths.
Time = distance / speed + stops × duration. Speed and stop length change only the estimate, never the route,
so "minimize time" and "minimize distance" are the same search.

## Algorithms
Nearest neighbor (greedy, O(n²)); 2-opt from the greedy route; simulated annealing (geometric cooling);
genetic (tournament, order crossover, inversion mutation, elitism, one greedy seed); OR-Tools guided local search.
Held-Karp checks small cases in the tests. None proves optimality for 195 capitals and no lower bound is computed.

## Results
Full problem, one CPU core, Python 3.12. Annealing and genetic: seeds 1–10. Others: 3 identical runs.
Reproduce with `python engine.py time` or `python engine.py fixed`.

Equal 2 s search budget (km):

| Algorithm | Best | Mean | Median | Worst | Std |
|---|---|---|---|---|---|
| Annealing | 147,868 | 150,382 | 150,391 | 152,849 | 1,476 |
| OR-Tools | 151,835 | 151,835 | 151,835 | 151,835 | 0 |
| 2-opt (0.04 s) | 157,863 | 157,863 | 157,863 | 157,863 | 0 |
| Genetic | 155,983 | 161,379 | 162,797 | 167,360 | 3,409 |
| Nearest neighbor (<0.01 s) | 184,354 | 184,354 | 184,354 | 184,354 | 0 |

Fixed iterations (300,000 annealing moves; 600 generations):

| Algorithm | Best | Mean | Median | Worst | Std | Mean s |
|---|---|---|---|---|---|---|
| Annealing | 149,405 | 154,686 | 154,150 | 160,747 | 2,952 | 0.52 |
| Genetic | 155,086 | 160,928 | 162,036 | 167,047 | 3,481 | 2.24 |

Times cover each solver call, excluding data loading and process start. 2-opt and greedy take what they need,
so their conditions are not equal to the budgeted methods. Time-budget results vary by machine.
OR-Tools repeated exactly here, which is not guaranteed elsewhere.

## Limitations
No country or capital text labels on the map (names appear on hover). No regional speeds. No Tailwind,
Framer Motion or Lucide. Each run starts a new process, adding startup delay. Frontend unit tests cover
filtering and lessons only. No authentication or rate limits: run it locally.

## Web deployment (Render)

The hosted version is two Render services described in `santa-route-optimizer/render.yaml` (set this as the Blueprint Path in Render):
a static site (React build) that calls a Python 3.12 web service (FastAPI) over HTTPS.
A public demo link will be added here once it is deployed.

| Service | Variable | Value |
|---|---|---|
| `santa-route-api` | `ALLOWED_ORIGINS` | the static site's URL, no trailing slash |
| `santa-route-web` | `VITE_API_BASE_URL` | the API's URL (read at build time) |

Limits of the hosted demo: one calculation at a time, runs stop after 10 minutes, and free hosting
sleeps when idle, so the first visit can be slow. Time-limited algorithms find longer routes on a slow
server than on a desktop computer. The Windows launcher and local use are unaffected.

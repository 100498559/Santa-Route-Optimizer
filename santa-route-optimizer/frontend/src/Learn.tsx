import {useState} from 'react'
import {API} from './api'
const S:[string,string,string?][]=[
['Travelling Salesman Problem','Find the shortest closed tour visiting each place once. Here the North Pole is the start and end.','minimize Σ d(π[i], π[i+1]),  π[n] = π[0]'],
['NP-hard and brute force','No polynomial-time exact method is known. With 195 capitals there are 195!/2 distinct tours, far too many to list. Held-Karp is exact in O(n² 2ⁿ); the tests use it on small sets.'],
['Haversine distance','Great-circle distance on a sphere of radius R = 6371.0088 km. It is not a real flight path.','a = sin²(Δφ/2) + cos φ1 · cos φ2 · sin²(Δλ/2)\nd = 2R · asin(√a)'],
['Heuristic, metaheuristic, exact','An exact method proves the optimum. A heuristic is a rule that finds good answers without proof. A metaheuristic is a general strategy that guides a heuristic out of dead ends.'],
['Nearest neighbor, O(n²)','Always fly to the closest capital not yet visited. Early choices can force long jumps later.','tour = [pole]\nwhile unvisited: add the closest to the last stop'],
['2-opt','Swap two edges by reversing the segment between them whenever that is shorter. Each pass is O(n²).','before:  a → b ··· c → e\nafter:   a → c ··· b → e\nΔ = d(a,c) + d(b,e) − d(a,b) − d(c,e) < 0'],
['Simulated annealing','Try a random reversal. Always keep improvements; keep a worse tour with a probability that falls as the temperature cools from 2000 to 1.','accept if Δ < 0 or random() < exp(−Δ/T)\nT = T0 · (T1/T0)^progress'],
['Genetic algorithm','A population of tours evolves. Fitter parents win 4-way tournaments, order crossover keeps each capital once, some children get a reversal, and the 4 best survive unchanged.','parent A: 1 [2 3] 4 5\nparent B: 5 4 3 2 1\nchild:    5 [2 3] 4 1'],
['Guided local search','OR-Tools penalizes long edges that keep appearing in local optima, which pushes the search elsewhere.','cost = distance + λ Σ penalty(edge) · d(edge)'],
['Local and global optimum, lower bounds','A local optimum cannot be improved by the chosen small moves. The global optimum is the best of all tours. A lower bound is a proven floor; none is computed here, so no optimality gap is reported. Quality is compared with the greedy baseline.','length │╲  ╱╲\n       │ ╲╱  ╲    ╱  ← local (left), global (lower right)\n       │      ╲__╱']]
S.push(['Benchmark method','Annealing and genetic run 10 seeds. Time mode gives them and OR-Tools the same search seconds, so results depend on the machine. Fixed mode repeats exactly by seed. Best shows luck; mean and median show typical quality.'])
export default function Learn(){const [code,setCode]=useState('')
const load=(k:string)=>fetch(API+'/api/source/'+k).then(r=>r.ok?r.text():Promise.reject()).then(setCode).catch(()=>setCode('Could not load the source.'))
return <article className="page"><div className="card"><h2>Read the Python source</h2><div className="row">{['nearest','2opt','annealing','genetic','ortools'].map(k=><button key={k} onClick={()=>load(k)}>{k}</button>)}</div>{code&&<pre>{code}</pre>}</div><div className="lessons">{S.map(([h,t,c])=><details className="card" key={h} open><summary><b>{h}</b></summary><p>{t}</p>{c&&<pre>{c}</pre>}</details>)}</div><p>References: Applegate et al., The Traveling Salesman Problem (2006); Kirkpatrick et al., Science (1983); Google OR-Tools routing documentation.</p></article>}

import {useEffect,useMemo,useRef,useState} from 'react'
import {LineChart,Line,BarChart,Bar,XAxis,YAxis,Tooltip,Legend,ResponsiveContainer} from 'recharts'
import MapView,{City} from './MapView'
import Learn from './Learn'
import {API} from './api'
const WAKING='Waking the server. On free hosting this can take about a minute.'
const NAMES:Record<string,string>={ortools:'OR-Tools guided search',nearest:'Nearest neighbor','2opt':'Nearest + 2-opt',annealing:'Simulated annealing',genetic:'Genetic algorithm'}
const n=(x:number)=>Math.round(x).toLocaleString()
const chart=(el:React.ReactElement)=><ResponsiveContainer width="100%" height={240}>{el}</ResponsiveContainer>
export default function App(){
  const [tab,setTab]=useState('Dashboard'),[all,setAll]=useState<City[]>([]),[off,setOff]=useState<string[]>([]),[cont,setCont]=useState('')
  const [p,setP]=useState({seed:1,time_limit:5,iterations:300000,generations:600,population:120,speed:900,stop:1,trials:10,budget:2})
  const [algo,setAlgo]=useState('ortools'),[objective,setObjective]=useState('distance'),[nodes,setNodes]=useState<City[]>([]),[tour,setTour]=useState<number[]>([])
  const [base,setBase]=useState(0),[hist,setHist]=useState<{iteration:number;current:number;best:number}[]>([])
  const [result,setResult]=useState<any>(),[status,setStatus]=useState('Ready'),[rows,setRows]=useState<any[]>([]),[mode,setMode]=useState('time')
  const [q,setQ]=useState(''),[sel,setSel]=useState<City>(),es=useRef<EventSource>()
  const [notice,setNotice]=useState('')
  useEffect(()=>{let live=true;const slow=setTimeout(()=>setNotice(WAKING),2500)
    ;(async()=>{for(let i=0;i<30&&live;i++){try{const r=await fetch(API+'/api/cities');if(!r.ok)throw 0;const c=await r.json()
        if(live){clearTimeout(slow);setNotice('');setAll(c);setNodes(c)}return}
      catch{if(live)setNotice(WAKING);await new Promise(done=>setTimeout(done,4000))}}
      if(live){setNotice('The server is unreachable. Reload the page to try again.')}})()
    return()=>{live=false;clearTimeout(slow)}},[])
  const wait=useRef<number>()
  const stop=(s='Stopped')=>{clearTimeout(wait.current);setNotice('');es.current?.close();setStatus(s)}
  const listen=(url:string,on:(m:any)=>void)=>{es.current?.close();const e=es.current=new EventSource(API+url);clearTimeout(wait.current);wait.current=window.setTimeout(()=>setNotice('Waiting for the server…'),4000);setStatus('Running');e.onmessage=x=>{clearTimeout(wait.current);setNotice('');on(JSON.parse(x.data))};e.onerror=()=>stop('Run failed')}
  const run=()=>{setResult(undefined);setHist([]);setTour([]);let best=Infinity
    const qs=new URLSearchParams({algorithm:algo,continents:cont,exclude:off.join(','),...Object.fromEntries(['seed','time_limit','iterations','generations','population'].map(k=>[k,String((p as any)[k])]))})
    listen('/api/solve?'+qs,m=>{
      if(m.nodes){setNodes(m.nodes);setBase(m.baseline);return}
      if(m.error)return stop(m.error)
      setTour(m.tour);best=Math.min(best,m.best??m.km);const b=best
      if(!m.done)setHist(h=>[...h,{iteration:m.iteration,current:m.km,best:b}]);else{setResult(m);stop('Finished')}})}
  const compare=()=>{setRows([]);listen(`/api/benchmark?trials=${p.trials}&time_limit=${p.budget}&mode=${mode}`,m=>m.error?stop(m.error):m.done?stop('Finished'):setRows(r=>[...r,m]))}
  const reset=()=>{stop('Ready');setResult(undefined);setHist([]);setTour([]);setRows([]);setOff([]);setCont('');setSel(undefined)}
  useEffect(()=>{es.current?.close();setStatus('Ready');setTour([]);setResult(undefined);setHist([])
    setNodes([{capital:'North Pole',country:'',lat:90,lon:0,iso:'POLE',continent:''},...all.filter(c=>(!cont||c.continent===cont)&&!off.includes(c.iso))])},[all,cont,off])
  const last=hist[hist.length-1],km=result?.km??last?.current
  const hours=(d:number)=>d/p.speed+(nodes.filter(c=>c.iso!=='POLE').length)*p.stop/60
  const trip=useMemo(()=>{if(!result)return[];let d=0,h=0;return result.legs.map((leg:number,i:number)=>{const c=nodes[result.tour[(i+1)%result.tour.length]];d+=leg;h+=leg/p.speed;const at=h;h+=p.stop/60;return{i:i+1,c,leg,d,at}})},[result,p.speed,p.stop])
  const arrivals=useMemo(()=>trip.map((t:any)=>t.at),[trip])
  const hit=(c:City)=>(c.capital+c.country).toLowerCase().includes(q.toLowerCase())&&(!cont||c.continent===cont)
  const num=(k:keyof typeof p,label:string)=><label>{label} <input type="number" min={k==='stop'?0:1} value={p[k]} onChange={e=>setP({...p,[k]:+e.target.value})}/></label>
  const csv=()=>{const keys=['algorithm','mode','budget','runs_count','best','mean','median','worst','std','seconds','gain_pct','runs']
    const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([[keys,...rows.map(r=>keys.map(k=>[r[k]].flat().join(' ')))].join('\n')]));a.download='benchmark.csv';a.click()}
  const bestMean=Math.min(...rows.map(r=>r.mean)),data=rows.map(r=>({...r,name:({nearest:'Greedy','2opt':'2-opt',annealing:'Annealing',genetic:'Genetic',ortools:'OR-Tools'} as any)[r.algorithm]}))
  return <main><header><h1>Santa Claus <span>Global Route Optimizer</span></h1>
    <nav>{['Dashboard','Compare','Learn the algorithm'].map(t=><button key={t} onClick={()=>setTab(t)} aria-pressed={tab===t}>{t}</button>)}</nav><div className="actions"><span id="status" role="status">{status}</span><button onClick={()=>status==='Running'&&stop('Cancelled')}>Stop</button><button onClick={reset}>Reset</button></div></header>
      {notice&&<p className="card" role="alert">{notice}</p>}
    <div className="dash" hidden={tab!=='Dashboard'}>
      <aside className="card side"><h2>Plan the flight</h2>
      <div>
        <label className="field">Algorithm<select id="algo" value={algo} onChange={e=>setAlgo(e.target.value)}>{Object.entries(NAMES).map(([k,v])=><option key={k} value={k}>{v}</option>)}</select>
        </label><label className="field">Objective<select value={objective} onChange={e=>setObjective(e.target.value)}><option value="distance">Minimize distance</option><option value="time">Minimize time</option></select>
        </label><label className="field">Destinations<select id="cont" value={cont} onChange={e=>setCont(e.target.value)}><option value="">Whole world</option>{[...new Set(all.map(c=>c.continent))].sort().map(c=><option key={c}>{c}</option>)}</select>
        </label><button className="primary" id="run" disabled={!all.length} onClick={run}>Optimize route</button></div>
      <details><summary>Settings</summary><div><h3>Travel estimate</h3>{num('speed','km/h')}{num('stop','Minutes per stop')}<h3>Optimizer</h3>{num('seed','Seed')}{num('time_limit','OR-Tools seconds')}{num('iterations','Annealing iterations')}{num('generations','Generations')}{num('population','Population')}</div></details>
      {objective==='time'&&<p>With one speed and equal stops, the shortest route is also the fastest, so both objectives run the same search.</p>}
      </aside><section className="content">
      <div className="stats">
        <div>Capitals<b>{nodes.filter(c=>c.iso!=='POLE').length}</b></div>
        <div>Distance<b id="km">{km?n(km)+' km':'—'}</b></div>
        <div>Travel time<b>{km?hours(km).toFixed(1)+' h':'—'}</b></div>
        <div>Algorithm<b>{NAMES[algo]}</b></div>
        <div>Runtime<b>{result?result.seconds.toFixed(2)+' s':'—'}</b></div>
        <div>Shorter than greedy<b>{result?(100*(base-result.km)/base).toFixed(1)+'%':'—'}</b></div></div>
      <div className="card globe"><MapView nodes={nodes} tour={tour} closed={!!result||algo!=='nearest'} selected={sel} arrivals={arrivals}/></div></section>
      {hist.length>0&&<div className="card wide"><h2>Convergence</h2><p>Step {last.iteration}: current {n(last.current)} km, best {n(last.best)} km.{algo==='nearest'&&' Partial route so far.'}</p>
        {chart(<LineChart data={hist}><XAxis dataKey="iteration"/><YAxis width={70} domain={['auto','auto']}/><Tooltip/><Legend/><Line dataKey="current" dot={false} stroke="#ff5066" isAnimationActive={false}/><Line dataKey="best" dot={false} stroke="#e5bd63" isAnimationActive={false}/></LineChart>)}</div>}
      <div className="card wide"><div className="row"><h2>Destinations and itinerary</h2><button onClick={()=>setOff([])} disabled={!off.length}>Include all</button></div><input id="search" placeholder="Search capital or country" value={q} onChange={e=>setQ(e.target.value)}/>
      <div className="scroll"><table><thead><tr><th>Include</th><th>Stop</th><th>Capital</th><th>Continent</th><th>Leg km</th><th>Total km</th><th>Arrival h</th></tr></thead><tbody>
        {(trip.length?trip:all.map(c=>({c}))).filter((t:any)=>hit(t.c)).map((t:any)=><tr key={t.c.iso} onClick={()=>setSel(t.c)}>
          <td>{t.c.iso!=='POLE'&&<input type="checkbox" checked={!off.includes(t.c.iso)} onClick={e=>e.stopPropagation()} onChange={()=>setOff(off.includes(t.c.iso)?off.filter(x=>x!==t.c.iso):[...off,t.c.iso])}/>}</td>
          <td>{t.i}</td><td>{t.c.capital}, {t.c.country}</td><td>{t.c.continent}</td><td>{t.leg&&n(t.leg)}</td><td>{t.d&&n(t.d)}</td><td>{t.at?.toFixed(1)}</td></tr>)}</tbody></table></div></div>
    </div>
    {tab==='Compare'&&<section className="page"><div className="card"><h2>Algorithm comparison</h2><p>Always the full 195-capital set, ignoring dashboard filters. OR-Tools stops at the seconds limit. Annealing and genetic use the same limit, or fixed iterations (reproducible by seed). Greedy and 2-opt stop by themselves; their repeats only measure time.</p>
      <label>Mode <select value={mode} onChange={e=>setMode(e.target.value)}><option value="time">Equal time budget</option><option value="fixed">Fixed iterations</option></select></label>
      <div className="row">{num('trials','Seeds')}{num('budget','Seconds per run')}<button className="primary" style={{width:'auto'}} id="compare" onClick={compare}>Run all algorithms</button><button onClick={csv} disabled={!rows.length}>Export CSV</button></div></div>
      {!rows.length&&<p>No results yet. Run all algorithms to compare them; this takes about a minute with the default settings.</p>}
      <div className="tiles">{rows.map(r=><div key={r.algorithm} className={'card'+(r.mean===bestMean?' best':'')}><h3>{NAMES[r.algorithm]}</h3><b>{n(r.mean)} km</b><small>mean, best {n(r.best)} km<br/>{r.seconds.toFixed(2)} s per run, {r.gain_pct.toFixed(1)}% under greedy</small></div>)}</div>
      <div className="card scroll" hidden={!rows.length}><table id="bench"><thead><tr>{['Algorithm','Best km','Mean km','Median km','Worst km','Std km','Mean seconds','Mean hours','Under greedy (mean)'].map(h=><th key={h}>{h}</th>)}</tr></thead><tbody>
        {rows.map(r=><tr key={r.algorithm}><td>{NAMES[r.algorithm]}{r.mean===bestMean&&' ★ lowest mean'}<br/><small>{r.seeded?`${r.runs_count} seeds`:r.identical?`same route in ${r.runs_count} runs`:`${r.runs_count} runs, routes differ`}</small></td><td>{n(r.best)}</td><td>{n(r.mean)}</td><td>{n(r.median)}</td><td>{n(r.worst)}</td><td>{n(r.std)}</td><td>{r.seconds.toFixed(2)}</td><td>{hours(r.mean).toFixed(1)}</td><td>{r.gain_pct.toFixed(1)}%</td></tr>)}</tbody></table></div>
      {rows.length>0&&<div className="charts"><div className="card"><h2>Distance, km</h2>{chart(<BarChart data={data}><XAxis dataKey="name"/><YAxis width={70}/><Tooltip/><Legend/><Bar isAnimationActive={false} dataKey="best" fill="#e5bd63"/><Bar isAnimationActive={false} dataKey="mean" fill="#ff5066"/><Bar isAnimationActive={false} dataKey="median" fill="#5fbf8f"/><Bar isAnimationActive={false} dataKey="worst" fill="#7f93c4"/></BarChart>)}
        </div><div className="card"><h2>Runtime, seconds</h2>{chart(<BarChart data={data}><XAxis dataKey="name"/><YAxis/><Tooltip/><Bar isAnimationActive={false} dataKey="seconds" fill="#e5bd63"/></BarChart>)}
        </div><div className="card"><h2>Distance by seed, km</h2>{chart(<LineChart data={Array.from({length:p.trials},(_,i)=>({seed:i+1,...Object.fromEntries(rows.filter(r=>r.seeded).map(r=>[r.algorithm,r.runs[i]]))}))}><XAxis dataKey="seed"/><YAxis width={70} domain={['auto','auto']}/><Tooltip/><Legend/><Line dataKey="annealing" stroke="#ff5066"/><Line dataKey="genetic" stroke="#e5bd63"/></LineChart>)}</div></div>}
    </section>}
    {tab==='Learn the algorithm'&&<Learn/>}
  </main>
}

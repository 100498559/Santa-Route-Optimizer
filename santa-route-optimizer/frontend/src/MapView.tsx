import {useEffect,useRef,useState} from 'react'
import maplibregl from 'maplibre-gl'
export type City={country:string;capital:string;lat:number;lon:number;iso:string;continent:string}
const R=Math.PI/180
const fc=(f:any[])=>({type:'FeatureCollection' as const,features:f})
/** Great-circle points; longitude is unwrapped so no line jumps across the date line. */
function arc(a:City,b:City,prev:number){
  const v=(c:City)=>[Math.cos(c.lat*R)*Math.cos(c.lon*R),Math.cos(c.lat*R)*Math.sin(c.lon*R),Math.sin(c.lat*R)]
  const p=v(a),q=v(b),w=Math.acos(Math.max(-1,Math.min(1,p[0]*q[0]+p[1]*q[1]+p[2]*q[2]))),s=Math.sin(w)||1
  return Array.from({length:24},(_,i)=>{const t=(i+1)/24,x=p.map((u,k)=>(Math.sin((1-t)*w)*u+Math.sin(t*w)*q[k])/s)
    let lon=Math.atan2(x[1],x[0])/R;while(lon-prev>180)lon-=360;while(lon-prev<-180)lon+=360;prev=lon
    return [lon,Math.atan2(x[2],Math.hypot(x[0],x[1]))/R]})
}
export default function MapView({nodes,tour,closed,selected,arrivals}:{nodes:City[];tour:number[];closed:boolean;selected?:City;arrivals:number[]}){
  const box=useRef<HTMLDivElement>(null),map=useRef<maplibregl.Map>(),path=useRef<number[][]>([]),marker=useRef<maplibregl.Marker>()
  const [ready,setReady]=useState(false),[playing,setPlaying]=useState(false),[speed,setSpeed]=useState(4),[pos,setPos]=useState(0)
  const [show,setShow]=useState({route:true,cities:true})
  useEffect(()=>{
    const m=map.current=new maplibregl.Map({container:box.current!,center:[10,35],zoom:2,style:{version:8,projection:{type:'globe'},
      sources:{land:{type:'geojson',data:'/land.json'},borders:{type:'geojson',data:'/borders.json'},route:{type:'geojson',data:fc([])},cities:{type:'geojson',data:fc([])}},
      layers:[{id:'sea',type:'background',paint:{'background-color':'#10234a'}},{id:'land',type:'fill',source:'land',paint:{'fill-color':'#31466f'}},
        {id:'borders',type:'line',source:'borders',paint:{'line-color':'#c5d3f5','line-width':1}},
        {id:'route',type:'line',source:'route',paint:{'line-color':'#ff5066','line-width':2}},
        {id:'cities',type:'circle',source:'cities',paint:{'circle-color':['case',['get','pole'],'#fff','#e5bd63'],'circle-radius':['case',['get','sel'],10,['get','pole'],7,4],'circle-stroke-width':1,'circle-stroke-color':'#0b1730'}}]}})
    const tip=new maplibregl.Popup({closeButton:false})
    m.on('mousemove','cities',e=>tip.setLngLat(e.lngLat).setText(e.features![0].properties.label).addTo(m))
    m.on('mouseleave','cities',()=>tip.remove())
    m.on('load',()=>setReady(true))
    marker.current=new maplibregl.Marker({element:Object.assign(document.createElement('div'),{className:'sleigh',textContent:'🛷',style:'font-size:30px'})})
    return ()=>m.remove()
  },[])
  const src=(id:string)=>map.current!.getSource(id) as maplibregl.GeoJSONSource
  useEffect(()=>{ if(!ready)return
    const order=new Map(tour.map((n,i)=>[n,i]))
    src('cities').setData(fc(nodes.map((c,i)=>({type:'Feature',geometry:{type:'Point',coordinates:[c.lon,c.lat]},
      properties:{pole:c.iso==='POLE',sel:c.iso===selected?.iso,label:`${order.has(i)?`#${order.get(i)} `:''}${c.capital} ${c.country}`}}))))
    if(selected)map.current!.flyTo({center:[selected.lon,selected.lat],zoom:3})
  },[ready,nodes,tour,selected])
  useEffect(()=>{ if(!ready)return
    const stops=closed?[...tour,0]:tour;let prev=0;const out:number[][]=[]
    for(let i=1;i<stops.length;i++){const s=arc(nodes[stops[i-1]],nodes[stops[i]],prev);prev=s[23][0];out.push(...s)}
    path.current=out;setPos(0);setPlaying(false);marker.current!.remove()
    src('route').setData(fc(out.length?[{type:'Feature',properties:{},geometry:{type:'LineString',coordinates:out}}]:[]))
  },[ready,nodes,tour,closed])
  useEffect(()=>{ if(ready)for(const k of ['route','cities'] as const)map.current!.setLayoutProperty(k,'visibility',show[k]?'visible':'none')},[ready,show])
  useEffect(()=>{ if(!playing)return
    const t=setInterval(()=>setPos(p=>Math.min(p+speed,path.current.length-1)),50);return()=>clearInterval(t)},[playing,speed])
  useEffect(()=>{const p=path.current[pos];if(p&&(playing||pos>0))marker.current!.setLngLat(p as [number,number]).addTo(map.current!)
    if(pos&&pos>=path.current.length-1)setPlaying(false)},[pos,playing])
  const leg=Math.min(Math.floor(pos/24),tour.length-1),name=(i:number)=>nodes[tour[i%tour.length]]?.capital
  return <>
    <div id="map" ref={box} data-ready={ready}/>
    <div className="row">
      <button onClick={()=>{if(pos>=path.current.length-1)setPos(0);setPlaying(!playing)}} disabled={!closed||!tour.length}>{playing?'Pause':'Play'}</button>
      <button onClick={()=>{setPos(0);setPlaying(true)}} disabled={!closed||!tour.length}>Restart</button>
      <label>Speed <input type="range" min={1} max={40} value={speed} onChange={e=>setSpeed(+e.target.value)}/></label>
      {(['route','cities'] as const).map(k=><label key={k}><input type="checkbox" checked={show[k]} onChange={()=>setShow({...show,[k]:!show[k]})}/>{k}</label>)}
      {closed&&tour.length>0&&<span id="progress">{name(leg)} to {name(leg+1)}, {Math.round(100*pos/Math.max(1,tour.length*24-1))}%, arrival at +{arrivals[leg]?.toFixed(1)} h</span>}
    </div></>
}

import React, {useEffect, useState} from "react";
import {createRoot} from "react-dom/client";
import {ResponsiveContainer, AreaChart, Area, XAxis, YAxis, Tooltip, CartesianGrid} from "recharts";
import "./style.css";

type Summary = { studies:number; completed:number; failed:number; events_last_minute:number };
type EventRow = {payload:{study_id:string; modality:string; event_type:string; event_time:string; model_version?:string; score_target?:string; retry_count?:number; error_code?:string; score?:number; duration_ms?:number}};
type History = {bucket:string; events:number; failed:number};
type ServiceStatus = {service:string; status:string; brokers?:number; detail?:string};
type Operations = {samples:number; inference_p50_ms:number|null; inference_p95_ms:number|null; inference_p99_ms:number|null; pipeline_p95_ms:number|null; consumer_lag:{group:string;lag:number}[]|null};
type Stream = {event_type:string; events:number; latest:string};
const views = ["Overview", "Imaging Studies", "AI Inference", "Streaming Operations", "Infrastructure", "Historical Analytics"] as const;
type View = typeof views[number];
async function get<T>(path:string):Promise<T>{const r=await fetch(path);if(!r.ok)throw new Error("Backend unavailable");return r.json();}
function App(){
 const [view,setView]=useState<View>("Overview");
 const [dark,setDark]=useState(true);
 const [summary,setSummary]=useState<Summary>();
 const [studies,setStudies]=useState<EventRow[]>([]);
 const [inference,setInference]=useState<EventRow[]>([]);
 const [history,setHistory]=useState<History[]>([]);
 const [streams,setStreams]=useState<Stream[]>([]);
 const [infrastructure,setInfrastructure]=useState<ServiceStatus[]>([]);
 const [operations,setOperations]=useState<Operations>();
 const [error,setError]=useState("");
 const [updated,setUpdated]=useState("");
 useEffect(()=>{let alive=true; async function refresh(){try{
 const [a,b,c,d,e,f,o]=await Promise.all([get<Summary>("/api/overview"),get<EventRow[]>("/api/studies"),get<EventRow[]>("/api/inference"),get<History[]>("/api/history"),get<Stream[]>("/api/streaming"),get<ServiceStatus[]>("/api/infrastructure"),get<Operations>("/api/operations").catch(()=>undefined)]);
 if(alive){setSummary(a);setStudies(b);setInference(c);setHistory(d);setStreams(e);setInfrastructure(f);setOperations(o);setError("");setUpdated(new Date().toLocaleTimeString());}
 }catch{if(alive)setError("Unable to reach the pipeline API. Retrying automatically.");}}
 void refresh();const timer=setInterval(refresh,10000);return()=>{alive=false;clearInterval(timer);};},[]);
 const timingCards = [["Inference p50", operations?.inference_p50_ms], ["Inference p95", operations?.inference_p95_ms], ["Inference p99", operations?.inference_p99_ms], ["Pipeline p95", operations?.pipeline_p95_ms]] as const;
 const timing=<section className="panel"><h2>Measured processing latency</h2><p>{operations ? `${operations.samples} completed inference samples` : "Timing data unavailable"}</p><div className="cards">{timingCards.map(([name,value])=><article className="panel metric" key={name}><span>{name}</span><strong>{value == null ? "—" : `${value.toFixed(1)} ms`}</strong></article>)}</div></section>;
 const lag=<section className="panel"><h2>Kafka consumer group lag</h2>{operations?.consumer_lag?.length ? <div className="table"><table><thead><tr><th>Consumer group</th><th>Unconsumed records</th></tr></thead><tbody>{operations.consumer_lag.map(row=><tr key={row.group}><td>{row.group}</td><td>{row.lag}</td></tr>)}</tbody></table></div>:<p>Live lag metrics unavailable.</p>}</section>;
 const cards=[["Studies received",summary?.studies],["Inference completed",summary?.completed],["Failed events",summary?.failed],["Events / minute",summary?.events_last_minute]] as const;
 const table=(rows:EventRow[])=><div className="table"><table><thead><tr>{["Study","Modality","Status","Timestamp","Model","Target","Score","Duration","Retries","Failure"].map(h=><th key={h}>{h}</th>)}</tr></thead><tbody>{rows.map(({payload:p},i)=><tr key={p.study_id+p.event_type+i}><td title={p.study_id}>{p.study_id.slice(0,12)}</td><td>{p.modality}</td><td>{p.event_type}</td><td>{new Date(p.event_time).toLocaleString()}</td><td>{p.model_version??"—"}</td><td>{p.score_target??"—"}</td><td>{p.score?.toFixed(3)??"—"}</td><td>{p.duration_ms?.toFixed(1)??"—"}</td><td>{p.retry_count??"—"}</td><td>{p.error_code??"—"}</td></tr>)}</tbody></table>{!rows.length&&<p>No records available.</p>}</div>;
 const chart=<section className="panel"><h2>Pipeline activity</h2><p>Events per minute · Past 24 hours</p>{history.length?<ResponsiveContainer width="100%" height={280}><AreaChart data={history}><CartesianGrid strokeDasharray="3 3" opacity={0.2}/><XAxis dataKey="bucket" tickFormatter={v=>new Date(v).toLocaleTimeString([], {hour:"2-digit",minute:"2-digit"})}/><YAxis allowDecimals={false}/><Tooltip/><Area dataKey="events" stroke="#27c4a6" fill="#27c4a6" fillOpacity={0.16}/><Area dataKey="failed" stroke="#e87979" fill="#e87979" fillOpacity={0.1}/></AreaChart></ResponsiveContainer>:<div className="empty">Waiting for recorded events</div>}</section>;
 return <div className={dark?"shell dark":"shell light"}><aside><div className="brand"><span className="mark">H</span><div>Hidden<small>IMAGING INTELLIGENCE</small></div></div><nav aria-label="Dashboard">{views.map(v=><button key={v} onClick={()=>setView(v)} aria-current={v===view?"page":undefined}>{v}</button>)}</nav><div className="research">Research prototype<br/>Experimental predictions</div></aside><main><header><div><span className="subtitle">OPERATIONS WORKSPACE</span><h1>{view}</h1><p>Intelligence beneath the surface.</p></div><button className="theme" onClick={()=>setDark(!dark)}>{dark?"Light mode":"Dark mode"}</button></header><div className="status" role="status"><span className={error?"dot offline":"dot"}/>{error|| (updated?"API connected · Updated "+updated:"Connecting to API…")}</div>
 {view==="Overview"&&<><div className="cards">{cards.map(([name,value])=><article className="panel metric" key={name}><span>{name}</span><strong>{value?.toLocaleString()??"—"}</strong></article>)}</div>{chart}<section className="panel"><h2>Recent studies</h2>{table(studies.slice(0,8))}</section></>}
 {view==="Imaging Studies"&&<section className="panel"><h2>Latest study events</h2>{table(studies)}</section>}
 {view==="AI Inference"&&<>{timing}<section className="panel"><h2>Inference results</h2><p>Experimental model scores. Clinical validity and calibration have not been established.</p>{table(inference)}</section></>}
 {view==="Streaming Operations"&&<>{lag}<section className="panel"><h2>Recorded topic activity</h2><div className="table"><table><thead><tr><th>Topic</th><th>Recorded events</th><th>Latest</th></tr></thead><tbody>{streams.map(s=><tr key={s.event_type}><td>{s.event_type}</td><td>{s.events}</td><td>{new Date(s.latest).toLocaleString()}</td></tr>)}</tbody></table></div></section></>}
 {view==="Infrastructure"&&<section className="panel"><h2>Service connectivity</h2><p>{error||(updated?"Live API checks completed.":"Waiting for API connectivity.")}</p><div className="table"><table><thead><tr><th>Service</th><th>Status</th></tr></thead><tbody>{infrastructure.map(service=><tr key={service.service}><td>{service.service}</td><td>{service.status}{service.brokers!==undefined?" · "+service.brokers+" broker(s)":""}{service.detail?" · "+service.detail:""}</td></tr>)}</tbody></table></div></section>}
 {view==="Historical Analytics"&&chart}</main></div>;
}
createRoot(document.getElementById("root")!).render(<App/>);

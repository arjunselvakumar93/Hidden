import React, {useEffect, useState, useRef, useCallback} from "react";
import {createRoot} from "react-dom/client";
import {ResponsiveContainer, AreaChart, Area, XAxis, YAxis, Tooltip, CartesianGrid} from "recharts";
import "./style.css";
import {recordedResponse} from "./recorded";
import {PresentationPanel, RecordedEvidence} from "./presentation";

type Summary = { studies:number; completed:number; failed:number; events_last_minute:number|null };
type EventRow = {payload:{correlation_id:string;study_id:string; modality:string; source?:string; event_type:string; event_time:string; model_version?:string; score_target?:string; retry_count?:number; error_code?:string; score?:number; duration_ms?:number}};
type History = {bucket:string; events:number; failed:number};
type ServiceStatus = {service:string; status:string; brokers?:number; detail?:string};
type LiveState = {status:string; state:{event_type:string;event_time:string;model_version?:string;score?:number;score_target?:string;retry_count?:number}|null};
type StorageSummary = {status:string; tables:{table:string;snapshot_count:number|null;records:number;data_files:number|null}[]};
type Operations = {samples:number; inference_p50_ms:number|null; inference_p95_ms:number|null; inference_p99_ms:number|null; pipeline_p95_ms:number|null; consumer_lag:{group:string;lag:number}[]|null};
type Stream = {event_type:string; events:number; latest:string|null;simulated?:number};
const views = ["Overview", "Imaging Studies", "AI Inference", "Streaming Operations", "Infrastructure", "Historical Analytics"] as const;
type View = typeof views[number] | "Recorded Evidence";
const recorded = import.meta.env.MODE === "recorded";
async function get<T>(path:string):Promise<T>{if(recorded)return recordedResponse<T>(path);const r=await fetch(path);if(!r.ok)throw new Error("Backend unavailable");return r.json();}
function App(){
 const [view,setView]=useState<View>("Overview");
 const [dark,setDark]=useState(true);
 const [local,setLocal]=useState(false);
 const [filter,setFilter]=useState("");
 const [revision,setRevision]=useState(0);
 const refreshNow=useCallback(()=>setRevision(v=>v+1),[]);
 const [localEvents,setLocalEvents]=useState<{event_type:string;simulated:number;event_time:string}[]>([]);
 useEffect(()=>{if(!recorded)fetch("/api/presentation/info").then(r=>r.ok?r.json():null).then(data=>{if(data?.mode==="presentation")setLocal(true)}).catch(()=>{});},[]);
 const [summary,setSummary]=useState<Summary>();
 const [studies,setStudies]=useState<EventRow[]>([]);
 const [inference,setInference]=useState<EventRow[]>([]);
 const [history,setHistory]=useState<History[]>([]);
 const [streams,setStreams]=useState<Stream[]>([]);
 const [infrastructure,setInfrastructure]=useState<ServiceStatus[]>([]);
 const liveRequest=useRef(0);
 const [live,setLive]=useState<LiveState>();
 const [selected,setSelected]=useState("");
 const [storage,setStorage]=useState<StorageSummary>();
 const [operations,setOperations]=useState<Operations>();
 const [error,setError]=useState("");
 const [updated,setUpdated]=useState("");
 useEffect(()=>{let alive=true; async function refresh(){
 void get<Operations>("/api/operations").then(value=>{if(alive)setOperations(value)}).catch(()=>{if(alive)setOperations(undefined)});
 void get<StorageSummary>("/api/history/storage").then(value=>{if(alive)setStorage(value)}).catch(()=>{if(alive)setStorage(undefined)});
 try{
 const [a,b,c,d,e,f]=await Promise.all([get<Summary>("/api/overview"),get<EventRow[]>("/api/studies"),get<EventRow[]>("/api/inference"),get<History[]>("/api/history"),get<Stream[]>("/api/streaming"),get<ServiceStatus[]>("/api/infrastructure")]);
 if(alive){setSummary(a);setStudies(b);setInference(c);setHistory(d);setStreams(e);setInfrastructure(f);setError("");setUpdated(new Date().toLocaleTimeString());}
 }catch{if(alive)setError("Unable to reach the pipeline API. Retrying automatically.");}}
 void refresh();const timer=setInterval(refresh,local?2000:10000);return()=>{alive=false;clearInterval(timer);};},[local,revision]);
 const timingCards = [["Inference p50", operations?.inference_p50_ms], ["Inference p95", operations?.inference_p95_ms], ["Inference p99", operations?.inference_p99_ms], ["Pipeline p95", operations?.pipeline_p95_ms]] as const;
 const timing=<section className="panel"><h2>{recorded?"Recorded processing measurements":"Measured processing latency"}</h2><p>{operations ? `${operations.samples} completed inference samples` : "Timing data unavailable"}</p><div className="cards">{timingCards.map(([name,value])=><article className="panel metric" key={name}><span>{name}</span><strong>{value == null ? "—" : `${value.toFixed(1)} ms`}</strong></article>)}</div></section>;
 const lag=<section className="panel"><h2>Kafka consumer group lag</h2>{operations?.consumer_lag?.length ? <div className="table"><table><thead><tr><th>Consumer group</th><th>Unconsumed records</th></tr></thead><tbody>{operations.consumer_lag.map(row=><tr key={row.group}><td>{row.group}</td><td>{row.lag}</td></tr>)}</tbody></table></div>:<p>{local?"Kafka is offline; distributed stages are simulated locally.":recorded?"Live Kafka metrics are unavailable in this recorded demo.":"Live lag metrics unavailable."}</p>}</section>;
 const cards=[["Studies received",summary?.studies],["Inference completed",summary?.completed],["Failed events",summary?.failed],["Events / minute",summary?.events_last_minute]] as const;
 async function loadLive(row:EventRow){const generation=++liveRequest.current;setSelected(row.payload.study_id.slice(0,12));setLive(undefined);setLocalEvents([]);try{const result=await get<LiveState>("/api/live-state/"+row.payload.correlation_id);if(generation===liveRequest.current){setLive(result);if(local){const events=await get<{event_type:string;simulated:number;event_time:string}[]>("/api/presentation/events/"+row.payload.correlation_id);if(generation===liveRequest.current)setLocalEvents(events);}}}catch{if(generation===liveRequest.current)setLive({status:"unavailable",state:null});}}
 const filtered=(rows:EventRow[])=>rows.filter(({payload:p})=>[p.source,p.study_id,p.event_type,p.score_target].some(v=>v?.toLowerCase().includes(filter.toLowerCase())));
 const table=(rows:EventRow[])=><div className="table"><table><thead><tr>{["Study","Modality","Status","Timestamp","Model","Target","Score","Duration","Retries","Failure"].map(h=><th key={h}>{h}</th>)}</tr></thead><tbody>{rows.map(({payload:p},i)=><tr key={p.study_id+p.event_type+i}><td title={p.study_id}>{view==="Imaging Studies"?<button className="study-link" onClick={()=>void loadLive({payload:p})}>{p.source??p.study_id.slice(0,12)}</button>:p.study_id.slice(0,12)}</td><td>{p.modality}</td><td>{p.event_type}</td><td>{new Date(p.event_time).toLocaleString()}</td><td>{p.model_version??"—"}</td><td>{p.score_target??"—"}</td><td>{p.score?.toFixed(3)??"—"}</td><td>{p.duration_ms?.toFixed(1)??"—"}</td><td>{p.retry_count??"—"}</td><td>{p.error_code??"—"}</td></tr>)}</tbody></table>{!rows.length&&<p>No records available.</p>}</div>;
 const chart=<section className="panel"><h2>Pipeline activity</h2><p>Events per minute · Past 24 hours</p>{history.length?<ResponsiveContainer width="100%" height={280}><AreaChart data={history}><CartesianGrid strokeDasharray="3 3" opacity={0.2}/><XAxis dataKey="bucket" tickFormatter={v=>new Date(v).toLocaleTimeString([], {hour:"2-digit",minute:"2-digit"})}/><YAxis allowDecimals={false}/><Tooltip/><Area isAnimationActive={false} dataKey="events" stroke="#27c4a6" fill="#27c4a6" fillOpacity={0.16}/><Area isAnimationActive={false} dataKey="failed" stroke="#e87979" fill="#e87979" fillOpacity={0.1}/></AreaChart></ResponsiveContainer>:<div className="empty">{recorded?"No recorded time series retained":"Waiting for recorded events"}</div>}</section>;
 return <div className={dark?"shell dark":"shell light"}><aside><div className="brand"><span className="mark">H</span><div>Hidden<small>IMAGING INTELLIGENCE</small></div></div><nav aria-label="Dashboard">{(local||recorded?[...views,"Recorded Evidence" as const]:views).map(v=><button key={v} onClick={()=>setView(v)} aria-current={v===view?"page":undefined}>{v}</button>)}</nav><div className="research">Research prototype<br/>Experimental predictions</div></aside><main><header><div><span className="subtitle">{local?"LOCAL PRESENTATION":recorded?"RECORDED PUBLIC DEMO":"OPERATIONS WORKSPACE"}</span><h1>{view}</h1><p>Intelligence beneath the surface.</p></div><button className="theme" onClick={()=>setDark(!dark)}>{dark?"Light mode":"Dark mode"}</button></header><div className="status" role="status"><span className={error?"dot offline":"dot"}/>{recorded?"Recorded synthetic CI evidence | offline":error||(updated?"API connected | Updated "+updated:"Connecting to API...")}</div>
 {(local||recorded)&&<p className="mode-banner">{local?"Local presentation: real CPU inference and SQLite history. Kafka, Flink, Fluss and Iceberg stages are simulated; infrastructure services are offline.":"Public static presentation: recorded synthetic evidence only. Inference and infrastructure are offline."}</p>}
 {view==="Overview"&&<>{local&&<PresentationPanel onChanged={refreshNow}/>}<div className="cards">{cards.map(([name,value])=><article className="panel metric" key={name}><span>{name}</span><strong>{value?.toLocaleString()??"—"}</strong></article>)}</div>{chart}<section className="panel"><h2>Recent studies</h2>{table(studies.slice(0,8))}</section></>}
 {view==="Imaging Studies"&&<><section className="panel"><h2>Latest study events</h2><p>{local?"Select a study to read its local lifecycle.":recorded?"One actual recorded synthetic result from CI.":"Select a study to read its Fluss current state."}</p>{(local||recorded)&&<label className="filter">Filter studies <input value={filter} onChange={e=>setFilter(e.target.value)} placeholder="Study, source or status"/></label>}{table(filtered(studies))}</section>{selected&&<section className="panel"><h2>{local?"Local current state (Fluss simulated)":recorded?"Recorded Fluss current state":"Fluss current state"}</h2><p>Study {selected}</p>{local&&<ol className="lifecycle-list">{localEvents.map((e,i)=><li key={i}>{e.event_type} | {e.simulated?"Simulated stage":"Actual local operation"}</li>)}</ol>}{!live?<p>Reading live state...</p>:live.state?<><p>{live.state.event_type} at {live.state.event_time}</p><p>{live.state.model_version??""} {live.state.score!=null?`Experimental ${live.state.score_target??"model"} score ${live.state.score.toFixed(3)}`:""} {live.state.retry_count!=null?`Retries ${live.state.retry_count}`:""}</p></>:<p>{live.status==="reachable"?"No current state found.":`Fluss live read ${live.status}.`}</p>}</section>}</>}
 {view==="AI Inference"&&<>{timing}<section className="panel"><h2>Inference results</h2><p>Experimental model scores. Clinical validity and calibration have not been established.</p>{(local||recorded)&&<label className="filter">Filter results <input value={filter} onChange={e=>setFilter(e.target.value)}/></label>}{table(filtered(inference))}</section></>}
 {view==="Streaming Operations"&&<>{lag}<section className="panel"><h2>{local?"Local lifecycle activity (simulated topics)":"Recorded topic activity"}</h2><div className="table"><table><thead><tr><th>Topic</th><th>Recorded events</th><th>Latest</th></tr></thead><tbody>{streams.map(s=><tr key={s.event_type}><td>{s.event_type}{local&&s.simulated?" | simulated":""}</td><td>{s.events}</td><td>{s.latest?new Date(s.latest).toLocaleString():"Not retained"}</td></tr>)}</tbody></table></div></section></>}
 {view==="Infrastructure"&&<section className="panel"><h2>Service connectivity</h2><p>{local?"Only local API, SQLite and on-demand CPU inference run here.":recorded?"Recorded CI verification; all services are offline.":error||(updated?"Live API checks completed.":"Waiting for API connectivity.")}</p><div className="table"><table><thead><tr><th>Service</th><th>Status</th></tr></thead><tbody>{infrastructure.map(service=><tr key={service.service}><td>{service.service}</td><td>{service.status}{service.brokers!==undefined?" · "+service.brokers+" broker(s)":""}{service.detail?" · "+service.detail:""}</td></tr>)}</tbody></table></div></section>}
 {view==="Historical Analytics"&&<>{chart}<section className="panel"><h2>{local?"SQLite historical storage (Iceberg simulated)":recorded?"Recorded Iceberg historical storage":"Iceberg historical storage"}</h2>{storage?.status==="reachable"||storage?.status==="local"||storage?.status==="recorded"?<div className="table"><table><thead><tr><th>Table</th><th>Historical records</th><th>Snapshots</th><th>Data files</th></tr></thead><tbody>{storage.tables.map(row=><tr key={row.table}><td>{row.table}</td><td>{row.records}</td><td>{local?"Not applicable":row.snapshot_count??"Not retained"}</td><td>{local?"Not applicable":row.data_files??"Not retained"}</td></tr>)}</tbody></table>{!storage.tables.length&&<p>No historical tables found.</p>}</div>:<p>Iceberg snapshot metadata {storage?.status??"unavailable"}.</p>}</section></>}{view==="Recorded Evidence"&&<RecordedEvidence/>}</main></div>;
}
createRoot(document.getElementById("root")!).render(<App/>);

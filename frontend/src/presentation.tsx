import {useEffect, useState} from "react";
import {evidenceRows,evidenceRun} from "./recorded";

type Info = {mode:string; active:string|null; model_cached:boolean; available_mib:number; min_free_mib:number; samples:{id:string;label:string}[]};
type Event = {event_type:string;event_time:string;simulated:number};
type Result = {state:{event_type:string;score?:number;score_target?:string;duration_ms?:number;error_code?:string}|null};

export function RecordedEvidence(){
  return <section className="panel"><h2>Verified full-stack evidence</h2><p>Recorded measurements from completed Linux CI experiments. Distributed services are not running in this presentation. The last row is a separately measured local research cohort.</p><div className="table"><table><thead><tr><th>Experiment</th><th>Recorded measurement</th></tr></thead><tbody>{evidenceRows.map(([name,value])=><tr key={name}><td>{name}</td><td>{value}</td></tr>)}</tbody></table></div><p><a href={evidenceRun} target="_blank" rel="noreferrer">Open actual GitHub Actions evidence</a></p></section>;
}

export function PresentationPanel({onChanged}:{onChanged:()=>void}){
  const [info,setInfo]=useState<Info>();
  const [sample,setSample]=useState("");
  const [file,setFile]=useState<File|null>(null);
  const [approved,setApproved]=useState(false);
  const [ident,setIdent]=useState("");
  const [events,setEvents]=useState<Event[]>([]);
  const [result,setResult]=useState<Result>();
  const [busy,setBusy]=useState(false);
  const [error,setError]=useState("");
  const [preview,setPreview]=useState("");
  useEffect(()=>{
    let alive=true;
    async function refresh(){try{const r=await fetch("/api/presentation/info");if(r.ok && alive){const data:Info=await r.json();setInfo(data);setSample(old=>old||data.samples[0]?.id||"");if(data.active)setIdent(old=>old||data.active||"");}}catch{/* core status handles connection errors */}}
    void refresh();const timer=setInterval(refresh,2000);return()=>{alive=false;clearInterval(timer);};
  },[]);
  useEffect(()=>{if(!file){setPreview("");return;}if(!/\.(png|jpe?g)$/i.test(file.name)){setPreview("");return;}const url=URL.createObjectURL(file);setPreview(url);return()=>URL.revokeObjectURL(url);},[file]);
  useEffect(()=>{
    if(!ident)return;
    let alive=true;
    async function poll(){try{const [a,b]=await Promise.all([fetch("/api/presentation/events/"+ident),fetch("/api/live-state/"+ident)]);if(!a.ok||!b.ok)return;const next:Result=await b.json();if(!alive)return;setEvents(await a.json());setResult(next);if(next.state?.event_type==="inference.completed"||next.state?.event_type==="inference.failed"){setBusy(false);onChanged();clearInterval(timer);}}catch{/* retry on the next poll */}}
    const timer=setInterval(poll,700);void poll();return()=>{alive=false;clearInterval(timer);};
  },[ident,onChanged]);
  async function submit(){
    setError("");setBusy(true);setEvents([]);setResult(undefined);
    try{
      const params=new URLSearchParams();
      if(file){const ext=file.name.split(".").pop()?.toLowerCase();params.set("image_format",ext==="jpg"?"jpeg":ext||"");params.set("approved",String(approved));}else params.set("sample_id",sample);
      const r=await fetch("/api/presentation/infer?"+params,{method:"POST",headers:{"X-Hidden-Presentation":"local","Content-Type":"application/octet-stream"},body:file||undefined});
      const body=await r.json();if(!r.ok)throw new Error(body.detail||"Inference could not start");setIdent(body.id);onChanged();
    }catch(e){setError(e instanceof Error?e.message:"Inference could not start");setBusy(false);}
  }
  return <section className="panel"><h2>Run real local CPU inference</h2><p>Choose a generated fixture or reviewed local frontal X-ray. Distributed stages are simulated locally; the checksummed research model runs on your CPU.</p>
    <div className="presentation-form"><div><label htmlFor="sample">Approved sample</label><select id="sample" value={file?"":sample} onChange={e=>{setSample(e.target.value);setFile(null);setApproved(false);}} disabled={busy||!!info?.active}><option value="" disabled>Select sample</option>{info?.samples.map(s=><option key={s.id} value={s.id}>{s.label}</option>)}</select><label htmlFor="upload">Or choose an approved local DICOM, PNG or JPEG</label><input id="upload" type="file" accept=".dcm,.png,.jpg,.jpeg" onChange={e=>{setFile(e.target.files?.[0]||null);setApproved(false);}} disabled={busy||!!info?.active}/>{file&&<label className="check"><input type="checkbox" checked={approved} onChange={e=>setApproved(e.target.checked)}/> I have reviewed this frontal X-ray and confirm it is approved and de-identified.</label>}<p>{info?`${info.available_mib} MiB available RAM · ${info.model_cached?"Model cached":"Model missing — run setup"}`:"Checking local runtime…"}</p><button className="primary" disabled={busy||!!info?.active||!info?.model_cached||(!sample&&!file)||!!file&&!approved} onClick={()=>void submit()}>{busy||info?.active?"Inference in progress…":"Run inference"}</button></div><div className="preview">{file?(preview?<img src={preview} alt="Approved local X-ray preview"/>:<p>DICOM selected; pixels are processed locally.</p>):sample?<img src={`/api/presentation/preview/${encodeURIComponent(sample)}`} alt="Selected X-ray preview"/>:null}</div></div>
    {error&&<p role="alert" className="presentation-alert">{error}</p>}
    {events.length>0&&<div className="lifecycle"><h3>Event lifecycle</h3><ol>{events.map((event,i)=><li key={i}><span>{event.event_type}</span><small>{event.simulated?"Simulated distributed stage":"Actual local operation"}</small></li>)}</ol></div>}
    {result?.state?.event_type==="inference.completed"&&<div className="result" role="status"><strong>Inference complete</strong><p>Experimental {result.state.score_target} score: {result.state.score?.toFixed(3)} · {result.state.duration_ms?.toFixed(1)} ms forward pass</p></div>}
    {result?.state?.event_type==="inference.failed"&&<p role="alert" className="presentation-alert">{result.state.error_code||"Local inference failed; check setup and available RAM."}</p>}
  </section>;
}

// Sanitized synthetic CI evidence only. No local or medical dataset is embedded.
export const evidenceRun = "https://github.com/arjunselvakumar93/Hidden/actions/runs/53163162563";
export const evidenceRows = [
  ["Full Compose synthetic studies", "33 completed, zero failures"],
  ["Kubernetes synthetic studies", "9 completed, zero failures"],
  ["Archive and history", "6 SHA-256 verified objects; 9 unique Iceberg records"],
  ["Fluss lifecycle log", "36 unique events"],
  ["Checkpoint recovery", "3 restored streaming jobs in 5 s"],
  ["Kubernetes pod recovery", "Storage 43 s; worker 6 s; API 12 s"],
  ["Monitoring and browser", "8 dashboards; 6 views"],
  ["Research model forward pass (local approved cohort)", "19 completed; p95 216.75 ms"],
];
const result = {study_id:"recorded-synthetic-study-1",correlation_id:"recorded-synthetic-study-1",source:"Recorded synthetic CI result",modality:"DX",event_type:"inference.completed",event_time:"2027-01-01T16:14:23.086Z",model_version:"xrv-1.3.5-densenet121-res224-all",score:0.23834937810897827,score_target:"Pneumonia",duration_ms:66.13687300000493,retry_count:0};
// One point-query result retained from the linked synthetic run; aggregate counts cover all nine.
const rows = [{payload: result}];
const responses:Record<string,unknown> = {
  "/api/overview": {studies:9,completed:9,failed:0,events_last_minute:null},
  "/api/studies": rows,
  "/api/inference": rows,
  "/api/history": [],
  "/api/streaming": ["study.received","study.validated","inference.requested","inference.completed"].map(event_type=>({event_type,events:9,latest:null})),
  "/api/infrastructure": ["Kafka","Flink","Fluss","Iceberg","Orthanc","SeaweedFS","PostgreSQL","Prometheus","Grafana","Kubernetes"].map(service=>({service,status:"Recorded verification in CI",detail:"Offline static presentation"})),
  "/api/operations": {samples:1,inference_p50_ms:null,inference_p95_ms:null,inference_p99_ms:null,pipeline_p95_ms:null,consumer_lag:null},
  "/api/history/storage": {status:"recorded",tables:[{table:"Iceberg events (recorded)",records:9,snapshot_count:null,data_files:null}]},
  "/api/live-state/recorded-synthetic-study-1": {status:"recorded",state:result},
};
export function recordedResponse<T>(path:string):T {
  if (!(path in responses)) throw new Error("Recorded evidence unavailable");
  return responses[path] as T;
}

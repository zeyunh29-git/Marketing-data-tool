import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { api, type Run } from "../lib/api";

export default function RunDetailPage() {
  const { id="" } = useParams();
  const [run, setRun] = useState<Run | null>(null);
  const [err, setErr] = useState<string | null>(null);

  useEffect(() => {
    let timer: number | undefined;
    const poll = async () => {
      try {
        const r = await api.runStatus(id);
        setRun(r);
        if (r.status === "Running") {
          timer = window.setTimeout(poll, 1500);
        }
      } catch (e: any) {
        setErr(e.message || "Failed to fetch run");
      }
    };
    poll();
    return () => { if (timer) window.clearTimeout(timer); };
  }, [id]);

  if (err) return <div className="container" style={{color:"#b91c1c"}}>{err}</div>;
  if (!run) return <div className="container">Loading run…</div>;

  const canDownload = run.status === "Succeeded" && run.artifact_path;

  return (
    <div className="container">
      <h1>Run {run.run_id}</h1>
      <div className="mt-2">
        <div className="card">
          <div><b>Event:</b> {run.event_name}</div>
          <div><b>Status:</b> {run.status}</div>
          <div><b>Started:</b> {new Date(run.started_at).toLocaleString()}</div>
          <div><b>Finished:</b> {run.finished_at ? new Date(run.finished_at).toLocaleString() : "-"}</div>
        </div>
      </div>
      <div className="mt-4">
        <button
          disabled={!canDownload}
          className="btn"
          onClick={() => api.exportXlsx(id)}
        >
          {canDownload ? "Download XLSX" : "Waiting for result…"}
        </button>
      </div>
    </div>
  );
}

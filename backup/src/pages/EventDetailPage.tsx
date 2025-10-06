import { useEffect, useState } from "react";
import { useParams, Link } from "react-router-dom";
import { api, type EventDetail } from "../lib/api";

export default function EventDetailPage() {
  const { id = "" } = useParams();
  const [data, setData] = useState<EventDetail | null>(null);
  const [err, setErr] = useState<string | null>(null);
  const [busy, setBusy] = useState(true);
  const [runBusy, setRunBusy] = useState(false);
  const [runId, setRunId] = useState<string | null>(null);

  useEffect(() => {
    (async () => {
      try {
        setBusy(true);
        const d = await api.getEvent(id);
        setData(d);
      } catch (e: any) {
        setErr(e.message || "Failed to load event");
      } finally {
        setBusy(false);
      }
    })();
  }, [id]);

  const execute = async (kind: "invite"|"reminder"|"reminder_simple") => {
    try {
      setRunBusy(true);
      const { run_id } = await api.executeEvent(id, { kind });
      setRunId(run_id);
    } catch (e: any) {
      alert(e.message || "Failed to start run");
    } finally {
      setRunBusy(false);
    }
  };

  if (busy) return <div className="container">Loading…</div>;
  if (err || !data) return <div className="container" style={{color:"#b91c1c"}}>{err || "Not found"}</div>;

  const { event, versions, criteria } = data;

  return (
    <div className="container">
      <div className="space-between">
        <h1>{event.event_name}</h1>
        <div className="flex">
          <button disabled={runBusy} onClick={()=>execute("invite")} className="btn">Run Invite</button>
          <button disabled={runBusy} onClick={()=>execute("reminder")} className="btn secondary">Run Reminder</button>
          <button disabled={runBusy} onClick={()=>execute("reminder_simple")} className="btn secondary">Run Reminder (Simple)</button>
          {runId && <Link className="link" to={`/runs/${runId}`}>View Run</Link>}
        </div>
      </div>

      <h2 className="mt-6">Versions</h2>
      <div className="card mt-2">
        <table className="table">
          <thead><tr>
            <th>version_id</th><th>version_no</th><th>reportmethod</th><th>tablename</th><th>tags</th>
          </tr></thead>
          <tbody>
            {versions?.map((v:any) => (
              <tr key={v.version_id}>
                <td>{v.version_id}</td>
                <td>{v.version_no}</td>
                <td>{v.reportmethod}</td>
                <td>{v.tablename}</td>
                <td>{v.tags}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <h2 className="mt-6">Criteria</h2>
      <div className="card mt-2">
        <table className="table">
          <thead><tr>
            <th>criteriacolumn</th><th>data_type</th><th>operator</th><th>start</th><th>end</th><th>criteriatype</th>
          </tr></thead>
          <tbody>
            {criteria?.map((c:any) => (
              <tr key={c.criteria_id}>
                <td>{c.criteriacolumn}</td>
                <td>{c.data_type}</td>
                <td>{c.operator}</td>
                <td>{String(c.start ?? "")}</td>
                <td>{String(c.end ?? "")}</td>
                <td>{c.criteriatype}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}


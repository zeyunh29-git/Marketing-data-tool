
import React from "react";
import {
  LineChart, Line, PieChart, Pie, Cell,
  ResponsiveContainer, Tooltip as RTooltip, Legend, XAxis, YAxis, CartesianGrid
} from "recharts";

// ---- API base (Vite) ----
const API_BASE_URL: string =
  (import.meta as any)?.env?.VITE_API_BASE_URL ?? "/api";

type Audience = {
  id: string;
  name: string;
  members?: number;
};

type SyncRun = {
  id: string;
  startedAt: string; // locale string
  status: "success" | "failed" | "running";
  records: number;
  notes?: string;
};

export default function MailchimpIntegrationConsole() {
  const [audiences, setAudiences] = React.useState<Audience[]>([]);
  const [selectedAudience, setSelectedAudience] = React.useState<string | null>(null);

  const [dashboardStats, setDashboardStats] = React.useState<any | null>(null);
  const [trendData, setTrendData] = React.useState<any[]>([]);

  const [runs, setRuns] = React.useState<SyncRun[]>([]);
  const [loading, setLoading] = React.useState<boolean>(false);
  const [error, setError] = React.useState<string | null>(null);

  const selectedAudienceObj = React.useMemo(
    () => audiences.find(a => a.id === selectedAudience) || null,
    [audiences, selectedAudience]
  );

  // Charts: compute completion donut from real stats only
  const completionData = React.useMemo(() => {
    const synced  = Number(dashboardStats?.total_synced  ?? 0);
    const pending = Number(dashboardStats?.total_pending ?? 0);
    const failed  = Number(dashboardStats?.total_failed  ?? 0);
    const hasAny  = synced || pending || failed;
    return hasAny ? [
      { name: "Synced",  value: synced },
      { name: "Pending", value: pending },
      { name: "Failed",  value: failed  },
    ] : null;
  }, [dashboardStats]);

  // ------------- Fetchers (strict, no mock fallbacks) -------------
  const fetchAudiences = async () => {
    const r = await fetch(`${API_BASE_URL}/mailchimp/audiences`);
    if (!r.ok) throw new Error(`Audiences HTTP ${r.status}`);
    const data = await r.json();
    const raw = data?.audiences ?? data?.lists ?? [];
    const list: Audience[] = raw.map((a: any) => ({
      id: String(a.id ?? a.list_id ?? a.audience_id),
      name: String(a.name ?? a.title ?? a.list_name ?? "Unnamed Audience"),
      members: Number(a.members ?? a.member_count ?? a.stats?.member_count ?? 0),
    }));
    setAudiences(list);
    if (list.length && !selectedAudience) setSelectedAudience(list[0].id);
  };

  const fetchDashboard = async () => {
    const r = await fetch(`${API_BASE_URL}/mailchimp/dashboard-stats`);
    if (!r.ok) throw new Error(`Dashboard HTTP ${r.status}`);
    const data = await r.json();
    setDashboardStats(data);
    setTrendData(Array.isArray(data?.trend_data) ? data.trend_data :
                 Array.isArray(data?.trend) ? data.trend : []);
  };

  const fetchRuns = async () => {
    const r = await fetch(`${API_BASE_URL}/mailchimp/runs?limit=10`);
    const ct = r.headers.get("content-type") || "";
    if (!r.ok) {
      const body = ct.includes("json") ? JSON.stringify(await r.json()) : await r.text();
      throw new Error(`Runs HTTP ${r.status} ${r.statusText} — ${body.slice(0,200)}`);
    }
    const data = await r.json();
    const raw = data?.runs ?? data?.items ?? [];
    const formatted: SyncRun[] = raw.map((run: any) => {
      const started = run.started_at ?? run.startedAt ?? run.created_at ?? Date.now();
      const status  = String(run.status ?? run.state ?? "running");
      return {
        id: String(run.run_id ?? run.id ?? run.uuid ?? started),
        startedAt: new Date(started).toLocaleString("en-AU"),
        status: status === "Succeeded" ? "success" : status === "Failed" ? "failed" : "running",
        records: Number(run.records_processed ?? run.records ?? run.count ?? 0),
        notes: run.error_message ?? (run.dry_run ? "Dry-run only" : "Committed"),
      };
    });
    setRuns(formatted);
  };

  const loadAll = async () => {
    setLoading(true);
    setError(null);
    try {
      await Promise.all([fetchAudiences(), fetchDashboard(), fetchRuns()]);
    } catch (e: any) {
      console.error(e);
      setError(e?.message ?? String(e));
    } finally {
      setLoading(false);
    }
  };

  React.useEffect(() => {
    loadAll();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // ------------- Actions -------------
  const handleRetry = () => loadAll();

  const handleRunSync = async (dryRun = true) => {
    if (!selectedAudience) {
      setError("Please choose an audience first.");
      return;
    }
    setError(null);
    setLoading(true);
    try {
      const r = await fetch(`${API_BASE_URL}/mailchimp/sync`, {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify({
          audience_id: selectedAudience,
          dry_run: dryRun,
          include_sms: false,
        }),
      });
      if (!r.ok) {
        const text = await r.text();
        throw new Error(`Sync HTTP ${r.status} — ${text.slice(0,200)}`);
      }
      await fetchRuns();
    } catch (e: any) {
      console.error(e);
      setError(e?.message ?? String(e));
    } finally {
      setLoading(false);
    }
  };

  // ------------- UI helpers -------------
  const badgeForStatus = (s: SyncRun["status"]) => {
    const base = "inline-flex items-center px-2 py-0.5 rounded text-xs font-medium";
    if (s === "success") return <span className={`${base} bg-green-100 text-green-800`}>Succeeded</span>;
    if (s === "failed")  return <span className={`${base} bg-red-100 text-red-800`}>Failed</span>;
    return <span className={`${base} bg-amber-100 text-amber-800`}>Running</span>;
  };

  // ------------- Render -------------
  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-semibold">Mailchimp Integration Console</h1>
        <div className="text-xs text-slate-500">API: {API_BASE_URL}</div>
      </div>

      {error && (
        <div className="rounded border border-red-300 bg-red-50 p-3 text-red-700">
          <div className="font-medium mb-2">Error</div>
          <pre className="whitespace-pre-wrap text-xs">{error}</pre>
          <button
            className="mt-2 inline-flex items-center rounded bg-white px-3 py-1 text-sm border border-slate-300 hover:bg-slate-50"
            onClick={handleRetry}
          >
            Retry
          </button>
        </div>
      )}

      {/* Controls */}
      <div className="flex flex-wrap gap-3 items-end">
        <div>
          <label className="block text-sm font-medium mb-1">Audience</label>
          <select
            className="border rounded px-3 py-2 min-w-[260px]"
            value={selectedAudience ?? ""}
            onChange={(e) => setSelectedAudience(e.target.value || null)}
          >
            <option value="" disabled>Select audience…</option>
            {audiences.map((a) => (
              <option key={a.id} value={a.id}>
                {a.name} {typeof a.members === "number" ? `(${a.members.toLocaleString()})` : ""}
              </option>
            ))}
          </select>
        </div>

        <div className="flex gap-2">
          <button
            onClick={() => handleRunSync(true)}
            className="inline-flex items-center rounded bg-amber-600 px-3 py-2 text-white hover:bg-amber-700 disabled:opacity-50"
            disabled={!selectedAudience || loading}
          >
            Run Sync (Dry Run)
          </button>
          <button
            onClick={() => handleRunSync(false)}
            className="inline-flex items-center rounded bg-blue-600 px-3 py-2 text-white hover:bg-blue-700 disabled:opacity-50"
            disabled={!selectedAudience || loading}
          >
            Run Sync (Commit)
          </button>
        </div>

        <button
          onClick={handleRetry}
          className="inline-flex items-center rounded bg-white px-3 py-2 border border-slate-300 hover:bg-slate-50 disabled:opacity-50"
          disabled={loading}
        >
          Refresh
        </button>
      </div>

      {/* Overview cards */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <div className="rounded border border-slate-200 bg-white p-4">
          <div className="text-sm text-slate-500">Audiences</div>
          <div className="mt-2 text-2xl font-semibold">{audiences.length}</div>
          <div className="mt-1 text-xs text-slate-500">
            {audiences.length ? audiences.map(a => a.name).join(" • ") : "No audiences"}
          </div>
        </div>

        <div className="rounded border border-slate-200 bg-white p-4">
          <div className="text-sm text-slate-500">Last Sync Status</div>
          <div className="mt-2 flex items-center gap-2">
            {runs[0] ? (
              <>
                {badgeForStatus(runs[0].status)}
                <span className="text-sm text-slate-600">{runs[0].startedAt}</span>
              </>
            ) : (
              <span className="text-sm text-slate-500">No runs yet</span>
            )}
          </div>
          <div className="mt-2 text-xs text-slate-500">
            {runs[0]?.records != null ? `${runs[0].records.toLocaleString()} records` : "—"}
          </div>
        </div>

        <div className="rounded border border-slate-200 bg-white p-4">
          <div className="text-sm text-slate-500">Total Synced</div>
          <div className="mt-2 text-2xl font-semibold">
            {Number(dashboardStats?.total_synced ?? 0).toLocaleString()}
          </div>
          <div className="mt-1 text-xs text-slate-500">Across all audiences</div>
        </div>

        <div className="rounded border border-slate-200 bg-white p-4">
          <div className="text-sm text-slate-500">Pending / Failed</div>
          <div className="mt-2 text-xl font-semibold">
            {Number(dashboardStats?.total_pending ?? 0).toLocaleString()} / {Number(dashboardStats?.total_failed ?? 0).toLocaleString()}
          </div>
          <div className="mt-1 text-xs text-slate-500">Awaiting / errors</div>
        </div>
      </div>

      {/* Charts */}
      <div className="grid gap-4 lg:grid-cols-2">
        <div className="rounded border border-slate-200 bg-white p-4">
          <div className="mb-2 text-sm text-slate-500">Sync trend</div>
          <div className="h-[240px]">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={trendData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="date" />
                <YAxis />
                <RTooltip />
                <Legend />
                <Line type="monotone" dataKey="synced" stroke="#4f46e5" activeDot={{ r: 6 }} />
                <Line type="monotone" dataKey="failed" stroke="#ef4444" />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="rounded border border-slate-200 bg-white p-4">
          <div className="mb-2 text-sm text-slate-500">Completion breakdown</div>
          <div className="h-[240px]">
            {completionData ? (
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie data={completionData} dataKey="value" nameKey="name" outerRadius={86} innerRadius={54} label>
                    {completionData.map((_, idx) => <Cell key={idx} />)}
                  </Pie>
                  <Legend />
                  <RTooltip />
                </PieChart>
              </ResponsiveContainer>
            ) : (
              <div className="h-full flex items-center justify-center text-sm text-slate-500">
                No completion data
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Recent runs */}
      <div className="rounded border border-slate-200 bg-white">
        <div className="px-4 py-3 border-b border-slate-200 text-sm font-medium">Recent Sync Runs</div>
        <div className="overflow-x-auto">
          <table className="min-w-full text-sm">
            <thead className="bg-slate-50">
              <tr>
                <th className="px-4 py-2 text-left font-semibold">Started</th>
                <th className="px-4 py-2 text-left font-semibold">Status</th>
                <th className="px-4 py-2 text-left font-semibold">Audience</th>
                <th className="px-4 py-2 text-left font-semibold">Records</th>
                <th className="px-4 py-2 text-left font-semibold">Notes</th>
              </tr>
            </thead>
            <tbody>
              {runs.length === 0 ? (
                <tr>
                  <td className="px-4 py-3 text-slate-500" colSpan={5}>No runs yet</td>
                </tr>
              ) : (
                runs.map((r) => (
                  <tr key={r.id} className="border-t border-slate-100">
                    <td className="px-4 py-3 whitespace-nowrap">{r.startedAt}</td>
                    <td className="px-4 py-3">{badgeForStatus(r.status)}</td>
                    <td className="px-4 py-3">{selectedAudienceObj?.name ?? "—"}</td>
                    <td className="px-4 py-3">{r.records.toLocaleString()}</td>
                    <td className="px-4 py-3 max-w-[36ch] truncate">{r.notes ?? "—"}</td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}

// Central API helper
export const API_BASE = import.meta.env.VITE_API_BASE_URL || "/api";

async function http<T>(url: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${url}`, {
    headers: { "Content-Type": "application/json" },
    credentials: "include",
    ...init,
  });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export type EventSummary = { event_id: string; event_name: string; status: string | null; updated_at: string | null };
export type EventDetail = {
  event: { event_id: string; event_name: string; status: string | null };
  versions: Array<any>;
  criteria: Array<any>;
};
export type Run = { run_id: string; event_name: string; status: "Running"|"Succeeded"|"Failed"; started_at: string; finished_at?: string; artifact_path?: string };
export type MemberSummary = {
  sub_fund: string;
  member_number: string;
  email: string;
  first_name: string;
  last_name: string;
  age: number;
  deceased: string;
  exited: string;
  unsub: string;
  bounce_backs: string;
};

export const api = {
  // Events
  listEvents: () => http<EventSummary[]>(`/events`),
  getEvent: (id: string) => http<EventDetail>(`/events/${encodeURIComponent(id)}`),
  createEvent: (data: any) => http(`/events`, { method: "POST", body: JSON.stringify(data) }),
  updateEvent: (id: string, data: any) => http(`/events/${encodeURIComponent(id)}`, { method: "PUT", body: JSON.stringify(data) }),
  deleteEvent: (id: string) => http(`/events/${encodeURIComponent(id)}`, { method: "DELETE" }),
  cloneEvent: (id: string) => http(`/events/${encodeURIComponent(id)}/clone`, { method: "POST" }),
  executeEvent: (id: string, body: any) => http(`/events/${encodeURIComponent(id)}/execute`, { method: "POST", body: JSON.stringify(body) }),

  // Members
  listMembers: (page = 1, pageSize = 10) => http<{ members: MemberSummary[]; total: number }>(`/members?page=${page}&pageSize=${pageSize}`),

  // Stats
  totalEvents: () => http<{ count: number }>(`/stats/total-events`),
  totalMembers: () => http<{ count: number }>(`/stats/total-members`),
  accumMembers: () => http<{ count: number }>(`/stats/accum-members`),
  pensionMembers: () => http<{ count: number }>(`/stats/pension-members`),

  // Runs
  runStatus: (runId: string) => http<Run>(`/runs/${encodeURIComponent(runId)}`),
  exportXlsx: (runId: string) => window.open(`${API_BASE}/export?runId=${encodeURIComponent(runId)}`, "_blank"),
};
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

export type EventSummary = { 
  event_Id: string; 
  event_category: string; 
  event_name: string; 
  email_date: string | null; 
  event_startdate: string | null; 
  event_enddate: string | null; 
  owner: string | null; 
  comments: string | null; 
  event_status: string | null; 
};

export type EventDetail = {
  event: { event_id: string; event_name: string; status: string | null };
  versions: Array<{
    reportmethod: string | null;
    tablename: string | null;
    tags: string | null;
    criteriacolumn: string | null;
    data_type: string | null;
    operator: string | null;
    start: string | null;
    end: string | null;
    comments: string | null;
    campaign_id: string | null;
  }>;
  criteria: Array<{
    criteriatype: string | null;
    criteriacolumn: string | null;
    data_type: string | null;
    operator: string | null;
    start: string | null;
    end: string | null;
    comments: string | null;
  }>;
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

export type ReportTemplate = {
  category: string;
  templatename: string;
  sqltext: string;
  comments?: string;
};

export type ReportResult = {
  columns: string[];
  data: any[][];
  totalRows: number;
  resultId?: string; // Optional for backward compatibility
};

export type ExcelExportResponse = {
  filePath: string;
  fileSize: number;
  rowsExported: number;
};

export type ChartData = {
  [key: string]: string | number;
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

  // Data Execution
  getCategories: () => http<Array<{event_category: string}>>(`/data-execution/categories`),
  getEventsByCategory: (category: string) => http<EventSummary[]>(`/data-execution/events/${encodeURIComponent(category)}`),
  executeDataEvent: (eventId: string, kind: "invite" | "reminder" | "reminder_simple") => 
    http<any>(`/data-execution/execute`, { 
      method: "POST", 
      body: JSON.stringify({ event_id: eventId, kind }) 
    }),

  // Reports
  getReportTemplates: (category: string) => http<ReportTemplate[]>(`/reports/templates?category=${encodeURIComponent(category)}`),
  createReportTemplate: (template: ReportTemplate) => http(`/reports/templates`, { 
    method: "POST", 
    body: JSON.stringify(template) 
  }),
  updateReportTemplate: (templatename: string, sqltext: string) => http(`/reports/templates/${encodeURIComponent(templatename)}`, { 
    method: "PUT", 
    body: JSON.stringify({ sqltext }) 
  }),
  runReportQuery: (sqltext: string) => http<ReportResult>(`/reports/query`, { 
    method: "POST", 
    body: JSON.stringify({ sqltext }) 
  }),
  generateSQLWithAI: (userInput: string, category: string = "Ad Hoc") => http<{
    generated_sql: string;
    schema_context: any;
    user_input: string;
    category: string;
  }>(`/reports/ai-generate-sql`, {
    method: "POST",
    body: JSON.stringify({ user_input: userInput, category })
  }),
  exportReportToExcel: (resultId: string, filePath: string) => http<ExcelExportResponse>(`/reports/export`, { 
    method: "POST", 
    body: JSON.stringify({ resultId, filePath }) 
  }),
  getSampleQuery: () => http<any>("/reports/sample-query"),

  // File Processing
  uploadExcelFile: async (file: File): Promise<any> => {
    const formData = new FormData();
    formData.append('file', file);
    
    const response = await fetch(`${API_BASE}/reports/upload-excel`, {
      method: 'POST',
      body: formData,
    });
    if (!response.ok) throw new Error('Failed to upload Excel file');
    return response.json();
  },

  processExcelFile: (filePath: string, columnMapping: Record<string, string>, selectedFields: string[], sqlFilter: string = "") => http<any>(`/reports/process-excel`, { 
    method: "POST", 
    body: JSON.stringify({ 
      file_path: filePath, 
      column_mapping: columnMapping,
      selected_fields: selectedFields,
      sql_filter: sqlFilter
    }) 
  }),

  getAvailableFields: () => http<any>(`/reports/available-fields`),

  exportEnhancedExcel: (resultId: string, filePath: string = "") => http<ExcelExportResponse>(`/reports/export-enhanced-excel`, { 
    method: "POST", 
    body: JSON.stringify({ resultId, filePath }) 
  }),

  // Dashboard Charts
  getAgeDistribution: () => http<ChartData[]>(`/dashboard/charts/age-distribution`),
  getGenderComposition: () => http<ChartData[]>(`/dashboard/charts/gender-composition`),
  getStateDistribution: () => http<ChartData[]>(`/dashboard/charts/state-distribution`),
  getTenureDistribution: () => http<ChartData[]>(`/dashboard/charts/tenure-distribution`),
  getJoinTrend: () => http<ChartData[]>(`/dashboard/charts/join-trend`),
  getBalanceDistribution: () => http<ChartData[]>(`/dashboard/charts/balance-distribution`),
  getTopEmployers: () => http<ChartData[]>(`/dashboard/charts/top-employers`),
  testDashboard: () => http<any>(`/dashboard/test`),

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
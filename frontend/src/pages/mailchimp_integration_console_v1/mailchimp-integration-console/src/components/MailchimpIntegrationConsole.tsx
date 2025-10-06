import React, { useMemo, useRef, useState } from "react";
import { motion } from "framer-motion";
import {
  Tabs,
  TabsList,
  TabsTrigger,
  TabsContent,
} from "@/components/ui/tabs";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Progress } from "@/components/ui/progress";
import { Textarea } from "@/components/ui/textarea";
import { Switch } from "@/components/ui/switch";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { Upload, Cloud, Settings, RefreshCw, Database, KeyRound, Link, Play, FileSpreadsheet, Loader2 } from "lucide-react";
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip as RTooltip, ResponsiveContainer, Legend, PieChart, Pie, Cell } from "recharts";

// --- Utility Types ---
type SyncRun = { id: string; startedAt: string; status: "success" | "failed" | "running"; records: number; notes?: string };

type Mapping = { header: string; field: string };

// --- Mock Data (replace with API calls) ---
const mockTrend = Array.from({ length: 12 }, (_, i) => ({
  month: new Date(2025, i, 1).toLocaleString("en-AU", { month: "short" }),
  synced: Math.floor(600 + Math.random() * 400),
  unsub: Math.floor(20 + Math.random() * 80),
}));

const mockAudiences = [
  { id: "a1", name: "Default Audience", members: 12450 },
  { id: "a2", name: "Employers (B2B)", members: 1350 },
  { id: "a3", name: "Members (Retail)", members: 8850 },
];

const pieData = [
  { name: "Synced", value: 92 },
  { name: "Pending", value: 6 },
  { name: "Failed", value: 2 },
];

const statusColors = {
  success: "bg-emerald-500",
  failed: "bg-rose-500",
  running: "bg-amber-500",
} as const;

// --- Component ---
export default function MailchimpIntegrationConsole() {
  const [activeTab, setActiveTab] = useState("dashboard");
  const [apiKey, setApiKey] = useState("");
  const [serverPrefix, setServerPrefix] = useState("");
  const [webhookUrl, setWebhookUrl] = useState("");
  const [selectedAudience, setSelectedAudience] = useState<string>(mockAudiences[0].id);
  const [dryRun, setDryRun] = useState(true);
  const [includeSMS, setIncludeSMS] = useState(false);
  const [progress, setProgress] = useState(0);
  const [isSyncing, setIsSyncing] = useState(false);
  const [runs, setRuns] = useState<SyncRun[]>([]);
  const [uploading, setUploading] = useState(false);
  const [file, setFile] = useState<File | null>(null);
  const [filePreview, setFilePreview] = useState<string[][]>([]);
  const [mappings, setMappings] = useState<Mapping[]>([]);
  const fileInputRef = useRef<HTMLInputElement | null>(null);

  const selectedAudienceObj = useMemo(
    () => mockAudiences.find((a) => a.id === selectedAudience)!,
    [selectedAudience]
  );

  function badgeForStatus(s: SyncRun["status"]) {
    const color = statusColors[s];
    return <span className={`inline-flex items-center rounded-full px-2 py-0.5 text-xs font-medium text-white ${color}`}>{s}</span>;
  }

  async function handleSaveSecrets() {
    // POST to your secrets store
    await fakeNetwork(900);
    alert("Saved Mailchimp credentials (API Key & Server Prefix). Replace with real API call to /api/mailchimp/secrets");
  }

  async function handleRegisterWebhook() {
    await fakeNetwork(900);
    alert("Webhook registered. Replace with real API call to /api/mailchimp/webhooks/register");
  }

  async function startSync() {
    setIsSyncing(true);
    setProgress(0);

    // Example of staged progress
    for (let i = 0; i <= 100; i += 5) {
      await fakeNetwork(120);
      setProgress(i);
    }

    const newRun: SyncRun = {
      id: String(Date.now()),
      startedAt: new Date().toLocaleString("en-AU"),
      status: Math.random() < 0.9 ? "success" : "failed",
      records: 1000 + Math.floor(Math.random() * 1500),
      notes: dryRun ? "Dry-run only" : "Committed",
    };
    setRuns((r) => [newRun, ...r].slice(0, 10));
    setIsSyncing(false);
  }

  function onSelectFile(e: React.ChangeEvent<HTMLInputElement>) {
    const f = e.target.files?.[0] || null;
    setFile(f);
    if (!f) return;

    const reader = new FileReader();
    reader.onload = () => {
      const text = String(reader.result || "");
      const rows = text.split(/\r?\n/).filter(Boolean).map((line) => line.split(","));
      setFilePreview(rows.slice(0, 10));
      const headers = rows[0] || [];
      // Initialise 1:1 mapping guesses
      const guesses = headers.map((h) => ({ header: h, field: guessField(h) }));
      setMappings(guesses);
    };
    reader.readAsText(f);
  }

  function updateMapping(header: string, newField: string) {
    setMappings((m) => m.map((x) => (x.header === header ? { ...x, field: newField } : x)));
  }

  async function handleUpload() {
    if (!file) return;
    setUploading(true);
    await fakeNetwork(1500);
    alert("Uploaded. Replace with real POST to /api/mailchimp/upload-subscribers \\nPayload: file + mappings + audience");
    setUploading(false);
  }

  return (
    <div className="min-h-screen w-full bg-gradient-to-b from-white to-slate-50 p-6">
      <div className="mx-auto max-w-7xl">
        <header className="mb-6 flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-semibold tracking-tight">Mailchimp Integration</h1>
            <p className="text-slate-600">Dashboard · Sync Status · Data Loading</p>
          </div>
          <div className="flex gap-2">
            <Button variant="outline" className="gap-2" onClick={() => setActiveTab("settings")}> <Settings className="h-4 w-4"/> Settings</Button>
            <Button className="gap-2" onClick={() => setActiveTab("sync")}> <RefreshCw className="h-4 w-4"/> Run Sync</Button>
          </div>
        </header>

        <Tabs value={activeTab} onValueChange={setActiveTab} className="w-full">
          <TabsList className="grid w-full grid-cols-4 rounded-2xl">
            <TabsTrigger value="dashboard" className="gap-2"><Cloud className="h-4 w-4"/>Dashboard</TabsTrigger>
            <TabsTrigger value="sync" className="gap-2"><RefreshCw className="h-4 w-4"/>Status & Sync</TabsTrigger>
            <TabsTrigger value="load" className="gap-2"><Upload className="h-4 w-4"/>Data Loading</TabsTrigger>
            <TabsTrigger value="settings" className="gap-2"><KeyRound className="h-4 w-4"/>Settings</TabsTrigger>
          </TabsList>

          {/* --- DASHBOARD --- */}
          <TabsContent value="dashboard" className="mt-6 space-y-6">
            <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
              <Card className="shadow-sm">
                <CardHeader className="pb-2">
                  <CardTitle className="text-base text-slate-500">Total Synced Members</CardTitle>
                </CardHeader>
                <CardContent>
                  <motion.div initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} className="text-4xl font-semibold">12,450</motion.div>
                  <div className="mt-2 text-xs text-slate-500">+4.2% vs last month</div>
                </CardContent>
              </Card>

              <Card className="shadow-sm">
                <CardHeader className="pb-2">
                  <CardTitle className="text-base text-slate-500">Audiences</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="text-4xl font-semibold">{mockAudiences.length}</div>
                  <div className="mt-2 text-xs text-slate-500">Default + Employers + Members</div>
                </CardContent>
              </Card>

              <Card className="shadow-sm">
                <CardHeader className="pb-2">
                  <CardTitle className="text-base text-slate-500">Last Sync Status</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="flex items-center gap-2">
                    {badgeForStatus(runs[0]?.status ?? "success")}
                    <span className="text-sm text-slate-600">{runs[0]?.startedAt ?? "Today 09:10"}</span>
                  </div>
                  <div className="mt-2 text-xs text-slate-500">{runs[0]?.records ?? 1840} records processed</div>
                </CardContent>
              </Card>
            </div>

            <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
              <Card className="lg:col-span-2 shadow-sm">
                <CardHeader>
                  <CardTitle>Sync Trend (12 months)</CardTitle>
                </CardHeader>
                <CardContent className="h-72">
                  <ResponsiveContainer width="100%" height="100%">
                    <LineChart data={mockTrend} margin={{ top: 10, right: 20, left: 0, bottom: 0 }}>
                      <CartesianGrid strokeDasharray="3 3"/>
                      <XAxis dataKey="month"/>
                      <YAxis/>
                      <RTooltip/>
                      <Legend/>
                      <Line type="monotone" dataKey="synced" dot={false}/>
                      <Line type="monotone" dataKey="unsub" dot={false}/>
                    </LineChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>

              <Card className="shadow-sm">
                <CardHeader>
                  <CardTitle>Sync Completion</CardTitle>
                </CardHeader>
                <CardContent className="h-72 flex flex-col items-center justify-center">
                  <ResponsiveContainer width="100%" height={220}>
                    <PieChart>
                      <Pie data={pieData} dataKey="value" nameKey="name" outerRadius={80} innerRadius={50} label>
                        {pieData.map((entry, index) => (
                          <Cell key={`cell-${index}`} />
                        ))}
                      </Pie>
                      <Legend />
                      <RTooltip />
                    </PieChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>
            </div>

            <Card className="shadow-sm">
              <CardHeader>
                <CardTitle>Recent Sync Runs</CardTitle>
              </CardHeader>
              <CardContent>
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead>Started</TableHead>
                      <TableHead>Status</TableHead>
                      <TableHead>Audience</TableHead>
                      <TableHead>Records</TableHead>
                      <TableHead>Notes</TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {(runs.length ? runs : [
                      { id: "r1", startedAt: "2025-09-24 11:32", status: "success", records: 1840, notes: "Committed" },
                      { id: "r0", startedAt: "2025-09-18 09:07", status: "failed", records: 320, notes: "API quota" },
                    ]).map((r) => (
                      <TableRow key={r.id}>
                        <TableCell className="whitespace-nowrap">{r.startedAt}</TableCell>
                        <TableCell>{badgeForStatus(r.status)}</TableCell>
                        <TableCell>{selectedAudienceObj.name}</TableCell>
                        <TableCell>{r.records.toLocaleString()}</TableCell>
                        <TableCell className="max-w-[24ch] truncate text-slate-600">{r.notes}</TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </CardContent>
            </Card>
          </TabsContent>

          {/* --- STATUS & SYNC --- */}
          <TabsContent value="sync" className="mt-6 space-y-6">
            <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
              <Card className="lg:col-span-2 shadow-sm">
                <CardHeader>
                  <CardTitle>Run Sync</CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
                    <div>
                      <Label>Audience</Label>
                      <Select value={selectedAudience} onValueChange={setSelectedAudience}>
                        <SelectTrigger className="mt-1"><SelectValue placeholder="Select audience"/></SelectTrigger>
                        <SelectContent>
                          {mockAudiences.map((a) => (
                            <SelectItem key={a.id} value={a.id}>{a.name}</SelectItem>
                          ))}
                        </SelectContent>
                      </Select>
                    </div>
                    <div className="flex items-center justify-between rounded-2xl border p-3">
                      <div>
                        <Label>Dry Run</Label>
                        <div className="text-xs text-slate-500">Validate only, no writes</div>
                      </div>
                      <Switch checked={dryRun} onCheckedChange={setDryRun}/>
                    </div>
                    <div className="flex items-center justify-between rounded-2xl border p-3">
                      <div>
                        <Label>Include SMS Tags</Label>
                        <div className="text-xs text-slate-500">Update phone/SMS segments</div>
                      </div>
                      <Switch checked={includeSMS} onCheckedChange={setIncludeSMS}/>
                    </div>
                  </div>

                  <div className="flex gap-2">
                    <Button disabled={isSyncing} className="gap-2" onClick={startSync}>
                      {isSyncing ? <Loader2 className="h-4 w-4 animate-spin"/> : <Play className="h-4 w-4"/>}
                      {isSyncing ? "Sync in progress..." : "Start Sync"}
                    </Button>
                    <Button variant="outline" className="gap-2" onClick={() => setRuns([])}>
                      <RefreshCw className="h-4 w-4"/> Clear History
                    </Button>
                  </div>

                  <div className="mt-4">
                    <Label>Progress</Label>
                    <Progress value={progress} className="mt-2"/>
                    <div className="mt-1 text-xs text-slate-500">{progress}%</div>
                  </div>

                  <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
                    <Card className="shadow-sm">
                      <CardHeader className="pb-2"><CardTitle className="text-sm">Pre-flight Checks</CardTitle></CardHeader>
                      <CardContent>
                        <ul className="list-disc pl-5 text-sm text-slate-700 space-y-1">
                          <li>Secrets configured (API key, server prefix)</li>
                          <li>Audience exists in Mailchimp</li>
                          <li>Webhook reachable (200 OK)</li>
                          <li>DB source connectivity (SQL/Views)</li>
                        </ul>
                      </CardContent>
                    </Card>
                    <Card className="shadow-sm">
                      <CardHeader className="pb-2"><CardTitle className="text-sm">Write Actions</CardTitle></CardHeader>
                      <CardContent>
                        <ul className="list-disc pl-5 text-sm text-slate-700 space-y-1">
                          <li>Upsert subscribers (email as key)</li>
                          <li>Apply tags (segment, sub-fund, state)</li>
                          <li>Update merge fields (first, last, phone)</li>
                          <li>Handle unsubscribes/bounces</li>
                        </ul>
                      </CardContent>
                    </Card>
                  </div>
                </CardContent>
              </Card>

              <Card className="shadow-sm">
                <CardHeader>
                  <CardTitle>Environment</CardTitle>
                </CardHeader>
                <CardContent className="space-y-3">
                  <div>
                    <Label>API Key</Label>
                    <Input type="password" placeholder="mc_api_key" value={apiKey} onChange={(e) => setApiKey(e.target.value)} className="mt-1"/>
                  </div>
                  <div>
                    <Label>Server Prefix</Label>
                    <Input placeholder="e.g. us21" value={serverPrefix} onChange={(e) => setServerPrefix(e.target.value)} className="mt-1"/>
                  </div>
                  <div>
                    <Label>Webhook URL</Label>
                    <div className="mt-1 flex gap-2">
                      <Input placeholder="https://api.example.com/mailchimp/webhook" value={webhookUrl} onChange={(e) => setWebhookUrl(e.target.value)} />
                      <Button variant="outline" className="gap-2" onClick={handleRegisterWebhook}><Link className="h-4 w-4"/> Register</Button>
                    </div>
                  </div>
                  <Button className="w-full gap-2" onClick={handleSaveSecrets}><KeyRound className="h-4 w-4"/> Save Credentials</Button>
                </CardContent>
              </Card>
            </div>

            <Card className="shadow-sm">
              <CardHeader>
                <CardTitle>Recent Runs</CardTitle>
              </CardHeader>
              <CardContent>
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead>#</TableHead>
                      <TableHead>Time</TableHead>
                      <TableHead>Status</TableHead>
                      <TableHead>Audience</TableHead>
                      <TableHead>Records</TableHead>
                      <TableHead>Log</TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {(runs.length ? runs : [
                      { id: "r1", startedAt: "2025-09-24 11:32", status: "success", records: 1840, notes: "Committed" },
                      { id: "r0", startedAt: "2025-09-18 09:07", status: "failed", records: 320, notes: "API quota" },
                    ]).map((r, idx) => (
                      <TableRow key={r.id}>
                        <TableCell>{idx + 1}</TableCell>
                        <TableCell className="whitespace-nowrap">{r.startedAt}</TableCell>
                        <TableCell>{badgeForStatus(r.status)}</TableCell>
                        <TableCell>{selectedAudienceObj.name}</TableCell>
                        <TableCell>{r.records.toLocaleString()}</TableCell>
                        <TableCell className="max-w-[40ch]">
                          <code className="text-xs text-slate-600">{r.notes}</code>
                        </TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </CardContent>
            </Card>
          </TabsContent>

          {/* --- DATA LOADING --- */}
          <TabsContent value="load" className="mt-6 space-y-6">
            <Card className="shadow-sm">
              <CardHeader>
                <CardTitle>Upload Subscribers (CSV/XLSX → Audience)</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
                  <div>
                    <Label>Target Audience</Label>
                    <Select value={selectedAudience} onValueChange={setSelectedAudience}>
                      <SelectTrigger className="mt-1"><SelectValue placeholder="Select audience"/></SelectTrigger>
                      <SelectContent>
                        {mockAudiences.map((a) => (
                          <SelectItem key={a.id} value={a.id}>{a.name}</SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                  </div>

                  <div className="flex items-center justify-between rounded-2xl border p-3">
                    <div>
                      <Label>Overwrite Existing</Label>
                      <div className="text-xs text-slate-500">Upsert by email</div>
                    </div>
                    <Switch defaultChecked/>
                  </div>

                  <div className="flex items-center justify-between rounded-2xl border p-3">
                    <div>
                      <Label>Auto-Tag</Label>
                      <div className="text-xs text-slate-500">Apply segment tags</div>
                    </div>
                    <Switch defaultChecked/>
                  </div>
                </div>

                <div className="rounded-2xl border border-dashed p-6 text-center">
                  <input ref={fileInputRef} type="file" accept=".csv,.txt" className="hidden" onChange={onSelectFile} />
                  <div className="mx-auto mb-3 flex h-12 w-12 items-center justify-center rounded-full bg-slate-100">
                    <FileSpreadsheet className="h-6 w-6"/>
                  </div>
                  <p className="text-sm text-slate-600">Drop your CSV here or</p>
                  <div className="mt-2">
                    <Button variant="outline" className="gap-2" onClick={() => fileInputRef.current?.click()}>
                      <Upload className="h-4 w-4"/> Choose file
                    </Button>
                  </div>
                  {file && <p className="mt-2 text-xs text-slate-500">Selected: {file.name}</p>}
                </div>

                {filePreview.length > 0 && (
                  <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
                    <Card className="shadow-sm">
                      <CardHeader className="pb-2"><CardTitle className="text-sm">Column Mapping</CardTitle></CardHeader>
                      <CardContent className="space-y-3">
                        {mappings.map((m) => (
                          <div key={m.header} className="grid grid-cols-5 items-center gap-2">
                            <Label className="col-span-2 truncate">{m.header}</Label>
                            <Select value={m.field} onValueChange={(v) => updateMapping(m.header, v)}>
                              <SelectTrigger className="col-span-3"><SelectValue placeholder="Map to..."/></SelectTrigger>
                              <SelectContent>
                                {"email,first_name,last_name,phone,state,postcode,subfund,member_number,segment,tag1,tag2".split(",").map((f) => (
                                  <SelectItem key={f} value={f}>{f}</SelectItem>
                                ))}
                              </SelectContent>
                            </Select>
                          </div>
                        ))}
                        <div className="pt-1 text-xs text-slate-500">Tip: Ensure at least the <span className="font-medium">email</span> field is mapped.</div>
                      </CardContent>
                    </Card>

                    <Card className="shadow-sm overflow-x-auto">
                      <CardHeader className="pb-2"><CardTitle className="text-sm">Preview (first 10 rows)</CardTitle></CardHeader>
                      <CardContent>
                        <Table>
                          <TableHeader>
                            <TableRow>
                              {filePreview[0]?.map((h, i) => (
                                <TableHead key={i} className="whitespace-nowrap">{h}</TableHead>
                              ))}
                            </TableRow>
                          </TableHeader>
                          <TableBody>
                            {filePreview.slice(1).map((row, rIdx) => (
                              <TableRow key={rIdx}>
                                {row.map((cell, cIdx) => (
                                  <TableCell key={cIdx} className="whitespace-nowrap text-xs">{cell}</TableCell>
                                ))}
                              </TableRow>
                            ))}
                          </TableBody>
                        </Table>
                      </CardContent>
                    </Card>
                  </div>
                )}

                <div className="flex items-center justify-end gap-2">
                  <Button variant="outline" onClick={() => { setFile(null); setFilePreview([]); }}>Reset</Button>
                  <Button className="gap-2" disabled={!file || uploading} onClick={handleUpload}>
                    {uploading ? <Loader2 className="h-4 w-4 animate-spin"/> : <Cloud className="h-4 w-4"/>}
                    {uploading ? "Uploading..." : "Upload & Import"}
                  </Button>
                </div>
              </CardContent>
            </Card>

            <Card className="shadow-sm">
              <CardHeader>
                <CardTitle>Validation & Logs</CardTitle>
              </CardHeader>
              <CardContent className="space-y-3">
                <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
                  <Stat icon={<Database className="h-4 w-4"/>} label="Rows parsed" value={filePreview.length ? filePreview.length - 1 : 0}/>
                  <Stat icon={<Cloud className="h-4 w-4"/>} label="Rows queued" value={filePreview.length ? Math.max(0, filePreview.length - 1) : 0}/>
                  <Stat icon={<RefreshCw className="h-4 w-4"/>} label="Errors" value={0}/>
                </div>
                <Textarea placeholder="Import logs will appear here..." className="min-h-[120px]"/>
              </CardContent>
            </Card>
          </TabsContent>

          {/* --- SETTINGS --- */}
          <TabsContent value="settings" className="mt-6 space-y-6">
            <Card className="shadow-sm">
              <CardHeader>
                <CardTitle>Backend Endpoints (expected)</CardTitle>
              </CardHeader>
              <CardContent className="space-y-2 text-sm text-slate-700">
                <ul className="list-disc pl-5 space-y-1">
                  <li><code>POST /api/mailchimp/secrets</code> – save <em>apiKey</em>, <em>serverPrefix</em> to secrets store</li>
                  <li><code>POST /api/mailchimp/webhooks/register</code> – register <em>webhookUrl</em> (events: subscribe, unsubscribe, clean, profile)</li>
                  <li><code>POST /api/mailchimp/sync</code> – trigger sync <em>{"{ audienceId, dryRun, includeSMS }"}</em></li>
                  <li><code>POST /api/mailchimp/upload-subscribers</code> – import CSV with mappings → queue jobs</li>
                  <li><code>GET /api/mailchimp/runs</code> – list recent runs</li>
                </ul>
              </CardContent>
            </Card>

            <Card className="shadow-sm">
              <CardHeader>
                <CardTitle>Security Notes</CardTitle>
              </CardHeader>
              <CardContent className="space-y-2 text-sm text-slate-700">
                <ul className="list-disc pl-5 space-y-1">
                  <li>Store secrets in KMS/KeyVault/Parameter Store. Never in localStorage.</li>
                  <li>Backend should use server-side Mailchimp SDK (or signed fetch) – no direct API calls from browser.</li>
                  <li>CSV is processed server-side; validate headers & rate-limit uploads.</li>
                  <li>All endpoints require JWT session; audit log actions with user + timestamp.</li>
                </ul>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      </div>
    </div>
  );
}

// --- Little helpers ---
function guessField(h: string) {
  const s = h.trim().toLowerCase();
  if (/(email|e-mail)/.test(s)) return "email";
  if (/first/.test(s)) return "first_name";
  if (/last|surname/.test(s)) return "last_name";
  if (/phone|mobile/.test(s)) return "phone";
  if (/state/.test(s)) return "state";
  if (/postcode|zip/.test(s)) return "postcode";
  if (/sub.?fund/.test(s)) return "subfund";
  if (/member/.test(s)) return "member_number";
  return "";
}

function Stat({ icon, label, value }: { icon: React.ReactNode; label: string; value: number | string }) {
  return (
    <div className="rounded-2xl border p-4">
      <div className="flex items-center gap-2 text-slate-600">{icon}<span className="text-sm">{label}</span></div>
      <div className="mt-1 text-2xl font-semibold">{String(value)}</div>
    </div>
  );
}

function fakeNetwork(ms = 600) {
  return new Promise((res) => setTimeout(res, ms));
}

import express from 'express';
import bodyParser from 'body-parser';
import cors from 'cors';
import fetch from 'node-fetch';
import multer from 'multer';
import FormData from 'form-data';

const app = express();
app.use(cors({ origin: true, credentials: true }));
app.use(bodyParser.json());

// Configure multer for file uploads
const upload = multer({ 
  storage: multer.memoryStorage(),
  limits: {
    fileSize: 10 * 1024 * 1024 // 10MB limit
  }
});

const PY_EXEC_URL = process.env.PY_EXEC_URL || 'http://localhost:8000';

// --- Auth ---
app.post("/auth/login", async (req, res) => {
  try {
    const r = await fetch(`${PY_EXEC_URL}/auth/verify`, {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify(req.body),
    });
    if (!r.ok) return res.status(r.status).send(await r.text());
    const data = await r.json();
    (req as any).session = { user: data.user };
    res.json({ ok: true, user: data.user });
  } catch (e) {
    res.status(500).json({ error: "Login failed" });
  }
});

// --- Events ---
app.get('/api/events', async (req, res) => {
  try {
    const r = await fetch(`${PY_EXEC_URL}/events`);
    if (!r.ok) return res.status(r.status).send(await r.text());
    const data = await r.json();
    res.json(data);
  } catch (e) {
    res.status(500).json({ error: "Failed to fetch events", details: e.message });
  }
});

app.get('/api/events/:id', async (req, res) => {
  try {
    const r = await fetch(`${PY_EXEC_URL}/events/${encodeURIComponent(req.params.id)}`);
    if (!r.ok) return res.status(r.status).send(await r.text());
    const data = await r.json();
    res.json(data);
  } catch (e) {
    res.status(500).json({ error: "Failed to fetch event details", details: e.message });
  }
});

app.post('/api/events', async (req, res) => {
  try {
    const r = await fetch(`${PY_EXEC_URL}/events`, {
      method: 'POST',
      headers: { 'content-type': 'application/json' },
      body: JSON.stringify(req.body),
    });
    if (!r.ok) return res.status(r.status).send(await r.text());
    const data = await r.json();
    res.json(data);
  } catch (e) {
    res.status(500).json({ error: "Failed to create event", details: e.message });
  }
});

app.put('/api/events/:id', async (req, res) => {
  try {
    const r = await fetch(`${PY_EXEC_URL}/events/${encodeURIComponent(req.params.id)}`, {
      method: 'PUT',
      headers: { 'content-type': 'application/json' },
      body: JSON.stringify(req.body),
    });
    if (!r.ok) return res.status(r.status).send(await r.text());
    const data = await r.json();
    res.json(data);
  } catch (e) {
    res.status(500).json({ error: "Failed to update event", details: e.message });
  }
});

app.delete('/api/events/:id', async (req, res) => {
  try {
    const r = await fetch(`${PY_EXEC_URL}/events/${encodeURIComponent(req.params.id)}`, {
      method: 'DELETE',
    });
    if (!r.ok) return res.status(r.status).send(await r.text());
    const data = await r.json();
    res.json(data);
  } catch (e) {
    res.status(500).json({ error: "Failed to delete event", details: e.message });
  }
});

app.post('/api/events/:id/clone', async (req, res) => {
  try {
    const r = await fetch(`${PY_EXEC_URL}/events/${encodeURIComponent(req.params.id)}/clone`, {
      method: 'POST',
      headers: { 'content-type': 'application/json' },
      body: JSON.stringify(req.body),
    });
    if (!r.ok) return res.status(r.status).send(await r.text());
    const data = await r.json();
    res.json(data);
  } catch (e) {
    res.status(500).json({ error: "Failed to clone event", details: e.message });
  }
});

app.post('/api/events/:id/execute', async (req, res) => {
  try {
    const r = await fetch(`${PY_EXEC_URL}/events/${encodeURIComponent(req.params.id)}/execute`, {
      method: 'POST',
      headers: { 'content-type': 'application/json' },
      body: JSON.stringify(req.body),
    });
    if (!r.ok) return res.status(r.status).send(await r.text());
    const data = await r.json();
    res.json(data);
  } catch (e) {
    res.status(500).json({ error: "Failed to execute event", details: e.message });
  }
});

// --- Members ---
app.get('/api/members', async (req, res) => {
  try {
    const { page = 1, pageSize = 10 } = req.query;
    const r = await fetch(`${PY_EXEC_URL}/members?page=${page}&pageSize=${pageSize}`);
    if (!r.ok) return res.status(r.status).send(await r.text());
    const data = await r.json();
    res.json(data);
  } catch (e) {
    res.status(500).json({ error: "Failed to fetch members", details: e.message });
  }
});

// --- Stats ---
app.get('/api/stats/total-events', async (req, res) => {
  try {
    const r = await fetch(`${PY_EXEC_URL}/stats/total-events`);
    if (!r.ok) return res.status(r.status).send(await r.text());
    const data = await r.json();
    res.json(data);
  } catch (e) {
    res.status(500).json({ error: "Failed to fetch total events", details: e.message });
  }
});

app.get('/api/stats/total-members', async (req, res) => {
  try {
    const r = await fetch(`${PY_EXEC_URL}/stats/total-members`);
    if (!r.ok) return res.status(r.status).send(await r.text());
    const data = await r.json();
    res.json(data);
  } catch (e) {
    res.status(500).json({ error: "Failed to fetch total members", details: e.message });
  }
});

app.get('/api/stats/accum-members', async (req, res) => {
  try {
    const r = await fetch(`${PY_EXEC_URL}/stats/accum-members`);
    if (!r.ok) return res.status(r.status).send(await r.text());
    const data = await r.json();
    res.json(data);
  } catch (e) {
    res.status(500).json({ error: "Failed to fetch accum members", details: e.message });
  }
});

app.get('/api/stats/pension-members', async (req, res) => {
  try {
    const r = await fetch(`${PY_EXEC_URL}/stats/pension-members`);
    if (!r.ok) return res.status(r.status).send(await r.text());
    const data = await r.json();
    res.json(data);
  } catch (e) {
    res.status(500).json({ error: "Failed to fetch pension members", details: e.message });
  }
});

// --- Dashboard Charts ---
app.get('/api/dashboard/test', async (req, res) => {
  try {
    const r = await fetch(`${PY_EXEC_URL}/dashboard/test`);
    if (!r.ok) return res.status(r.status).send(await r.text());
    const data = await r.json();
    res.json(data);
  } catch (e) {
    res.status(500).json({ error: "Failed to test dashboard", details: e.message });
  }
});

app.get('/api/dashboard/charts/age-distribution', async (req, res) => {
  try {
    const r = await fetch(`${PY_EXEC_URL}/dashboard/charts/age-distribution`);
    if (!r.ok) return res.status(r.status).send(await r.text());
    const data = await r.json();
    res.json(data);
  } catch (e) {
    res.status(500).json({ error: "Failed to fetch age distribution", details: e.message });
  }
});

app.get('/api/dashboard/charts/gender-composition', async (req, res) => {
  try {
    const r = await fetch(`${PY_EXEC_URL}/dashboard/charts/gender-composition`);
    if (!r.ok) return res.status(r.status).send(await r.text());
    const data = await r.json();
    res.json(data);
  } catch (e) {
    res.status(500).json({ error: "Failed to fetch gender composition", details: e.message });
  }
});

app.get('/api/dashboard/charts/state-distribution', async (req, res) => {
  try {
    const r = await fetch(`${PY_EXEC_URL}/dashboard/charts/state-distribution`);
    if (!r.ok) return res.status(r.status).send(await r.text());
    const data = await r.json();
    res.json(data);
  } catch (e) {
    res.status(500).json({ error: "Failed to fetch state distribution", details: e.message });
  }
});

app.get('/api/dashboard/charts/tenure-distribution', async (req, res) => {
  try {
    const r = await fetch(`${PY_EXEC_URL}/dashboard/charts/tenure-distribution`);
    if (!r.ok) return res.status(r.status).send(await r.text());
    const data = await r.json();
    res.json(data);
  } catch (e) {
    res.status(500).json({ error: "Failed to fetch tenure distribution", details: e.message });
  }
});

app.get('/api/dashboard/charts/join-trend', async (req, res) => {
  try {
    const r = await fetch(`${PY_EXEC_URL}/dashboard/charts/join-trend`);
    if (!r.ok) return res.status(r.status).send(await r.text());
    const data = await r.json();
    res.json(data);
  } catch (e) {
    res.status(500).json({ error: "Failed to fetch join trend", details: e.message });
  }
});

app.get('/api/dashboard/charts/balance-distribution', async (req, res) => {
  try {
    const r = await fetch(`${PY_EXEC_URL}/dashboard/charts/balance-distribution`);
    if (!r.ok) return res.status(r.status).send(await r.text());
    const data = await r.json();
    res.json(data);
  } catch (e) {
    res.status(500).json({ error: "Failed to fetch balance distribution", details: e.message });
  }
});

app.get('/api/dashboard/charts/top-employers', async (req, res) => {
  try {
    const r = await fetch(`${PY_EXEC_URL}/dashboard/charts/top-employers`);
    if (!r.ok) return res.status(r.status).send(await r.text());
    const data = await r.json();
    res.json(data);
  } catch (e) {
    res.status(500).json({ error: "Failed to fetch top employers", details: e.message });
  }
});

// --- Runs (existing) ---
app.get('/api/runs/:id', async (req, res) => {
  try {
    const r = await fetch(`${PY_EXEC_URL}/runs/${encodeURIComponent(req.params.id)}`);
    if (!r.ok) return res.status(r.status).send(await r.text());
    const data = await r.json();
    res.json(data);
  } catch (e) {
    res.status(500).json({ error: "Failed to fetch run", details: e.message });
  }
});

app.get('/api/runs/:id/export', async (req, res) => {
  try {
    const r = await fetch(`${PY_EXEC_URL}/runs/${encodeURIComponent(req.params.id)}/export`);
    if (!r.ok) return res.status(r.status).send(await r.text());
    const data = await r.text();
    res.setHeader('Content-Disposition', 'attachment; filename="test.xlsx"');
    res.send(data);
  } catch (e) {
    res.status(500).json({ error: "Failed to export run", details: e.message });
  }
});

// --- Test Excel Export ---
app.get('/api/test-excel', async (req, res) => {
  try {
    const r = await fetch(`${PY_EXEC_URL}/test-excel`);
    if (!r.ok) return res.status(r.status).send(await r.text());
    const data = await r.json();
    res.json(data);
  } catch (e) {
    res.status(500).json({ error: "Failed to test Excel export", details: e.message });
  }
});

// --- Reports ---
app.get('/api/reports/templates', async (req, res) => {
  try {
    const category = req.query.category;
    const r = await fetch(`${PY_EXEC_URL}/reports/templates?category=${encodeURIComponent(category)}`);
    if (!r.ok) return res.status(r.status).send(await r.text());
    const data = await r.json();
    res.json(data);
  } catch (e) {
    res.status(500).json({ error: "Failed to fetch report templates", details: e.message });
  }
});

app.post('/api/reports/templates', async (req, res) => {
  try {
    const r = await fetch(`${PY_EXEC_URL}/reports/templates`, {
      method: 'POST',
      headers: { 'content-type': 'application/json' },
      body: JSON.stringify(req.body),
    });
    if (!r.ok) return res.status(r.status).send(await r.text());
    const data = await r.json();
    res.json(data);
  } catch (e) {
    res.status(500).json({ error: "Failed to create report template", details: e.message });
  }
});

app.put('/api/reports/templates/:templatename', async (req, res) => {
  try {
    const r = await fetch(`${PY_EXEC_URL}/reports/templates/${encodeURIComponent(req.params.templatename)}`, {
      method: 'PUT',
      headers: { 'content-type': 'application/json' },
      body: JSON.stringify(req.body),
    });
    if (!r.ok) return res.status(r.status).send(await r.text());
    const data = await r.json();
    res.json(data);
  } catch (e) {
    res.status(500).json({ error: "Failed to update report template", details: e.message });
  }
});

app.post('/api/reports/query', async (req, res) => {
  try {
    const r = await fetch(`${PY_EXEC_URL}/reports/query`, {
      method: 'POST',
      headers: { 'content-type': 'application/json' },
      body: JSON.stringify(req.body),
    });
    if (!r.ok) return res.status(r.status).send(await r.text());
    const data = await r.json();
    res.json(data);
  } catch (e) {
    res.status(500).json({ error: "Failed to run report query", details: e.message });
  }
});

app.post('/api/reports/export', async (req, res) => {
  try {
    const r = await fetch(`${PY_EXEC_URL}/reports/export`, {
      method: 'POST',
      headers: { 'content-type': 'application/json' },
      body: JSON.stringify(req.body),
    });
    if (!r.ok) return res.status(r.status).send(await r.text());
    const data = await r.json();
    res.json(data);
  } catch (e) {
    res.status(500).json({ error: "Failed to export report", details: e.message });
  }
});

// --- File Processing ---
app.post('/api/reports/upload-excel', upload.single('file'), async (req, res) => {
  try {
    if (!req.file) {
      return res.status(400).json({ error: "No file uploaded." });
    }

    const form = new FormData();
    form.append('file', req.file.buffer, {
      filename: req.file.originalname,
      contentType: req.file.mimetype,
    });

    const r = await fetch(`${PY_EXEC_URL}/reports/upload-excel`, {
      method: 'POST',
      headers: form.getHeaders(),
      body: form,
    });
    if (!r.ok) return res.status(r.status).send(await r.text());
    const data = await r.json();
    res.json(data);
  } catch (e) {
    res.status(500).json({ error: "Failed to upload Excel file", details: e.message });
  }
});

app.post('/api/reports/process-excel', async (req, res) => {
  try {
    const r = await fetch(`${PY_EXEC_URL}/reports/process-excel`, {
      method: 'POST',
      headers: { 'content-type': 'application/json' },
      body: JSON.stringify(req.body),
    });
    if (!r.ok) return res.status(r.status).send(await r.text());
    const data = await r.json();
    res.json(data);
  } catch (e) {
    res.status(500).json({ error: "Failed to process Excel file", details: e.message });
  }
});

app.get('/api/reports/available-fields', async (req, res) => {
  try {
    const r = await fetch(`${PY_EXEC_URL}/reports/available-fields`);
    if (!r.ok) return res.status(r.status).send(await r.text());
    const data = await r.json();
    res.json(data);
  } catch (e) {
    res.status(500).json({ error: "Failed to get available fields", details: e.message });
  }
});

app.post('/api/reports/export-enhanced-excel', async (req, res) => {
  try {
    const r = await fetch(`${PY_EXEC_URL}/reports/export-enhanced-excel`, {
      method: 'POST',
      headers: { 'content-type': 'application/json' },
      body: JSON.stringify(req.body),
    });
    if (!r.ok) return res.status(r.status).send(await r.text());
    const data = await r.json();
    res.json(data);
  } catch (e) {
    res.status(500).json({ error: "Failed to export enhanced Excel file", details: e.message });
  }
});

  // Sample query endpoint
  app.get('/api/reports/sample-query', async (req, res) => {
    try {
      const response = await fetch(`${PY_EXEC_URL}/reports/sample-query`);
      const data = await response.json();
      res.json(data);
    } catch (error) {
      console.error('Error fetching sample query:', error);
      res.status(500).json({ error: 'Failed to fetch sample query' });
    }
  });

  // Debug columns endpoint
  app.get('/api/reports/debug-columns', async (req, res) => {
    try {
      const response = await fetch(`${PY_EXEC_URL}/reports/debug-columns`);
      const data = await response.json();
      res.json(data);
    } catch (error) {
      console.error('Error fetching debug columns:', error);
      res.status(500).json({ error: 'Failed to fetch debug columns' });
    }
  });

  // Test mapping endpoint
  app.post('/api/reports/test-mapping', async (req, res) => {
    try {
      const response = await fetch(`${PY_EXEC_URL}/reports/test-mapping`, {
        method: 'POST',
        headers: { 'content-type': 'application/json' },
        body: JSON.stringify(req.body),
      });
      const data = await response.json();
      res.json(data);
    } catch (error) {
      console.error('Error testing mapping:', error);
      res.status(500).json({ error: 'Failed to test mapping' });
    }
  });

// --- Mailchimp Integration Endpoints ---
app.post('/api/mailchimp/secrets', async (req, res) => {
  try {
    const r = await fetch(`${PY_EXEC_URL}/mailchimp/secrets`, {
      method: 'POST',
      headers: { 'content-type': 'application/json' },
      body: JSON.stringify(req.body),
    });
    if (!r.ok) return res.status(r.status).send(await r.text());
    const data = await r.json();
    res.json(data);
  } catch (e) {
    res.status(500).json({ error: "Failed to save Mailchimp secrets", details: e.message });
  }
});

app.post('/api/mailchimp/webhooks/register', async (req, res) => {
  try {
    const r = await fetch(`${PY_EXEC_URL}/mailchimp/webhooks/register`, {
      method: 'POST',
      headers: { 'content-type': 'application/json' },
      body: JSON.stringify(req.body),
    });
    if (!r.ok) return res.status(r.status).send(await r.text());
    const data = await r.json();
    res.json(data);
  } catch (e) {
    res.status(500).json({ error: "Failed to register webhook", details: e.message });
  }
});

app.get('/api/mailchimp/audiences', async (req, res) => {
  try {
    const r = await fetch(`${PY_EXEC_URL}/mailchimp/audiences`);
    if (!r.ok) return res.status(r.status).send(await r.text());
    const data = await r.json();
    res.json(data);
  } catch (e) {
    res.status(500).json({ error: "Failed to get audiences", details: e.message });
  }
});

app.get('/api/mailchimp/audiences/:audienceId/members', async (req, res) => {
  try {
    const { audienceId } = req.params;
    const { count = 10 } = req.query;
    const r = await fetch(`${PY_EXEC_URL}/mailchimp/audiences/${audienceId}/members?count=${count}`);
    if (!r.ok) return res.status(r.status).send(await r.text());
    const data = await r.json();
    res.json(data);
  } catch (e) {
    res.status(500).json({ error: "Failed to get audience members", details: e.message });
  }
});

app.post('/api/mailchimp/sync', async (req, res) => {
  try {
    const r = await fetch(`${PY_EXEC_URL}/mailchimp/sync`, {
      method: 'POST',
      headers: { 'content-type': 'application/json' },
      body: JSON.stringify(req.body),
    });
    if (!r.ok) return res.status(r.status).send(await r.text());
    const data = await r.json();
    res.json(data);
  } catch (e) {
    res.status(500).json({ error: "Failed to trigger sync", details: e.message });
  }
});

app.post('/api/mailchimp/upload-subscribers', async (req, res) => {
  try {
    const r = await fetch(`${PY_EXEC_URL}/mailchimp/upload-subscribers`, {
      method: 'POST',
      headers: { 'content-type': 'application/json' },
      body: JSON.stringify(req.body),
    });
    if (!r.ok) return res.status(r.status).send(await r.text());
    const data = await r.json();
    res.json(data);
  } catch (e) {
    res.status(500).json({ error: "Failed to upload subscribers", details: e.message });
  }
});

app.get('/api/mailchimp/runs', async (req, res) => {
  try {
    const { limit = 10 } = req.query;
    const r = await fetch(`${PY_EXEC_URL}/mailchimp/runs?limit=${limit}`);
    if (!r.ok) return res.status(r.status).send(await r.text());
    const data = await r.json();
    res.json(data);
  } catch (e) {
    res.status(500).json({ error: "Failed to get runs", details: e.message });
  }
});

app.get('/api/mailchimp/test-connection', async (req, res) => {
  try {
    const r = await fetch(`${PY_EXEC_URL}/mailchimp/test-connection`);
    if (!r.ok) return res.status(r.status).send(await r.text());
    const data = await r.json();
    res.json(data);
  } catch (e) {
    res.status(500).json({ error: "Failed to test connection", details: e.message });
  }
});

app.get('/api/mailchimp/dashboard-stats', async (req, res) => {
  try {
    const r = await fetch(`${PY_EXEC_URL}/mailchimp/dashboard-stats`);
    if (!r.ok) return res.status(r.status).send(await r.text());
    const data = await r.json();
    res.json(data);
  } catch (e) {
    res.status(500).json({ error: "Failed to get dashboard stats", details: e.message });
  }
});

const port = 8080;
app.listen(port, () => console.log(`Node API listening on ${port}`));

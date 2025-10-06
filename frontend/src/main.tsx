// src/main.tsx
import React from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";

import "./index.css";

import AppLayout from "./AppLayout"; // <-- new layout

import Dashboard from "./pages/Dashboard";
import EventsPage from "./pages/EventsPage";
import EventDetailPage from "./pages/EventDetailPage";
import RunDetailPage from "./pages/RunDetailPage";
import ReportsPage from "./pages/ReportsPage";
import DataExecutionPage from "./pages/DataExecutionPage";
import LoginPage from "./pages/LoginPage";
import MailchimpIntegrationConsole from "./pages/MailchimpIntegrationConsole";

const root = document.getElementById("root");
if (!root) throw new Error("#root not found");

createRoot(root).render(
  <React.StrictMode>
    <BrowserRouter>
      <Routes>
        <Route element={<AppLayout />}>
          <Route path="/" element={<Navigate to="/dashboard" replace />} />
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/events" element={<EventsPage />} />
          <Route path="/events/:id" element={<EventDetailPage />} />
          <Route path="/runs/:id" element={<RunDetailPage />} />
          <Route path="/reports" element={<ReportsPage />} />
          <Route path="/data-execution" element={<DataExecutionPage />} />
          <Route path="/mailchimp" element={<MailchimpIntegrationConsole />} />
        </Route>

        {/* routes outside layout, if any (e.g., login) */}
        <Route path="/login" element={<LoginPage />} />
      </Routes>
    </BrowserRouter>
  </React.StrictMode>
);

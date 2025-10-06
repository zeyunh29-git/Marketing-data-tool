import { useEffect, useState } from "react";
import { api } from "../lib/api";

interface Category {
  event_category: string;
}

interface Event {
  event_Id: string;
  event_name: string;
  event_category: string;
  event_startdate: string | null;
}

interface ExecutionResult {
  run_id: string;
  status: string;
  message: string;
  export_counts: {
    admin_count: number;
    non_admin_count: number;
    total_count: number;
  };
  file_paths: {
    admin_file: string;
    non_admin_file: string;
  };
}

export default function DataExecutionPage() {
  const [categories, setCategories] = useState<Category[]>([]);
  const [events, setEvents] = useState<Event[]>([]);
  const [selectedCategory, setSelectedCategory] = useState<string>("");
  const [selectedEvent, setSelectedEvent] = useState<string>("");
  const [loading, setLoading] = useState(false);
  const [executionResult, setExecutionResult] = useState<ExecutionResult | null>(null);
  const [error, setError] = useState<string | null>(null);

  // Load categories on component mount
  useEffect(() => {
    loadCategories();
  }, []);

  // Load events when category changes
  useEffect(() => {
    if (selectedCategory) {
      loadEvents(selectedCategory);
    } else {
      setEvents([]);
      setSelectedEvent("");
    }
  }, [selectedCategory]);

  const loadCategories = async () => {
    try {
      const response = await api.getCategories();
      setCategories(response);
    } catch (err: any) {
      setError("Failed to load categories: " + err.message);
    }
  };

  const loadEvents = async (category: string) => {
    try {
      const response = await api.getEventsByCategory(category);
      setEvents(response);
      setSelectedEvent(""); // Reset event selection
    } catch (err: any) {
      setError("Failed to load events: " + err.message);
    }
  };

  const executeEvent = async (kind: "invite" | "reminder" | "reminder_simple") => {
    if (!selectedEvent) {
      setError("Please select an event first");
      return;
    }

    setLoading(true);
    setError(null);
    setExecutionResult(null);

    try {
      const result = await api.executeDataEvent(selectedEvent, kind);
      setExecutionResult(result);
    } catch (err: any) {
      setError("Execution failed: " + err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="container mx-auto p-6">
      <h1 className="text-3xl font-bold mb-6">Data Execution</h1>
      
      {/* Category Selection */}
      <div className="mb-6">
        <label className="block text-sm font-medium text-gray-700 mb-2">
          Select Category
        </label>
        <select
          value={selectedCategory}
          onChange={(e) => setSelectedCategory(e.target.value)}
          className="w-full p-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
        >
          <option value="">-- Select a category --</option>
          {categories.map((category) => (
            <option key={category.event_category} value={category.event_category}>
              {category.event_category}
            </option>
          ))}
        </select>
      </div>

      {/* Event Selection */}
      {selectedCategory && (
        <div className="mb-6">
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Select Event (Future events only)
          </label>
          <select
            value={selectedEvent}
            onChange={(e) => setSelectedEvent(e.target.value)}
            className="w-full p-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
          >
            <option value="">-- Select an event --</option>
            {events.map((event) => (
              <option key={event.event_Id} value={event.event_Id}>
                {event.event_name} ({event.event_startdate ? new Date(event.event_startdate).toLocaleDateString() : 'No start date'})
              </option>
            ))}
          </select>
        </div>
      )}

      {/* Execution Options */}
      {selectedEvent && (
        <div className="mb-6">
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Execution Options
          </label>
          <div className="flex gap-4">
            <button
              onClick={() => executeEvent("invite")}
              disabled={loading}
              className="px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {loading ? "Processing..." : "Invite"}
            </button>
            <button
              onClick={() => executeEvent("reminder")}
              disabled={loading}
              className="px-4 py-2 bg-green-600 text-white rounded-md hover:bg-green-700 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {loading ? "Processing..." : "Reminder"}
            </button>
            <button
              onClick={() => executeEvent("reminder_simple")}
              disabled={loading}
              className="px-4 py-2 bg-orange-600 text-white rounded-md hover:bg-orange-700 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {loading ? "Processing..." : "Simple Reminder"}
            </button>
          </div>
        </div>
      )}

      {/* Error Display */}
      {error && (
        <div className="mb-6 p-4 bg-red-100 border border-red-400 text-red-700 rounded-md">
          {error}
        </div>
      )}

      {/* Execution Results */}
      {executionResult && (
        <div className="mb-6 p-6 bg-green-50 border border-green-200 rounded-md">
          <h3 className="text-lg font-semibold text-green-800 mb-4">Execution Completed Successfully</h3>
          
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {/* Counts */}
            <div>
              <h4 className="font-medium text-green-700 mb-2">Export Counts</h4>
              <div className="space-y-2">
                <div className="flex justify-between">
                  <span>Admin Users:</span>
                  <span className="font-semibold">{executionResult.export_counts.admin_count}</span>
                </div>
                <div className="flex justify-between">
                  <span>Non-Admin Users:</span>
                  <span className="font-semibold">{executionResult.export_counts.non_admin_count}</span>
                </div>
                <div className="flex justify-between border-t pt-2">
                  <span className="font-medium">Total:</span>
                  <span className="font-bold">{executionResult.export_counts.total_count}</span>
                </div>
              </div>
            </div>

            {/* File Paths */}
            <div>
              <h4 className="font-medium text-green-700 mb-2">Exported Files</h4>
              <div className="space-y-2">
                <div>
                  <span className="text-sm text-gray-600">Admin File:</span>
                  <div className="text-sm font-mono bg-gray-100 p-2 rounded">
                    {executionResult.file_paths.admin_file}
                  </div>
                </div>
                <div>
                  <span className="text-sm text-gray-600">Non-Admin File:</span>
                  <div className="text-sm font-mono bg-gray-100 p-2 rounded">
                    {executionResult.file_paths.non_admin_file}
                  </div>
                </div>
              </div>
            </div>
          </div>

          <div className="mt-4 text-sm text-green-600">
            Run ID: {executionResult.run_id}
          </div>
        </div>
      )}

      {/* Instructions */}
      <div className="mt-8 p-4 bg-blue-50 border border-blue-200 rounded-md">
        <h3 className="text-lg font-semibold text-blue-800 mb-2">How it works</h3>
        <ul className="text-sm text-blue-700 space-y-1">
          <li>• Select a category to see available events</li>
                     <li>• Only future events (start date &gt;= today) are shown</li>
          <li>• Choose an execution type: Invite, Reminder, or Simple Reminder</li>
          <li>• The system will call the appropriate stored procedure</li>
          <li>• Data is exported to F:\reports\[category]\ directory</li>
          <li>• Separate files are created for admin and non-admin users</li>
          <li>• Counts are displayed for each exported table</li>
        </ul>
      </div>
    </div>
  );
}

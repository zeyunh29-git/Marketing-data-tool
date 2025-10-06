import { useEffect, useState } from "react";
import { EventsTable, EventRow } from "../components/dashboard/EventsTable";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Plus, Calendar, Filter } from "lucide-react";
import { api } from "../lib/api";

const PAGE_SIZE = 10;

export default function EventsPage() {
  const [data, setData] = useState<EventRow[]>([]);
  const [err, setErr] = useState<string | null>(null);
  const [busy, setBusy] = useState(true);
  const [page, setPage] = useState(1);

  useEffect(() => {
    (async () => {
      try {
        setBusy(true);
        const rows = await api.listEvents();
        setData(rows);
      } catch (e: any) {
        setErr(e.message || "Failed to load events");
      } finally {
        setBusy(false);
      }
    })();
  }, []);

  const total = data.length;
  const pagedEvents = data.slice((page - 1) * PAGE_SIZE, page * PAGE_SIZE);

  // Action handlers (replace with real logic as needed)
  const handleEdit = (event: EventRow) => {
    alert(`Edit event: ${event.event_name}`);
    // TODO: Open edit dialog or navigate to edit page
  };
  const handleDelete = async (event: EventRow) => {
    if (window.confirm(`Delete event: ${event.event_name}?`)) {
      try {
        await api.deleteEvent(event.event_id);
        setData(data.filter(e => e.event_id !== event.event_id));
      } catch (e: any) {
        alert(e.message || "Failed to delete event");
      }
    }
  };
  const handleClone = async (event: EventRow) => {
    alert(`Clone event: ${event.event_name}`);
    // TODO: Call api.cloneEvent(event.event_id) and refresh list
  };
  const handleExecute = async (event: EventRow) => {
    alert(`Execute event: ${event.event_name}`);
    // TODO: Call api.executeEvent(event.event_id, {...})
  };

  if (busy) return <div className="container">Loading events…</div>;
  if (err) return <div className="container" style={{ color: "#b91c1c" }}>{err}</div>;

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">Events</h1>
          <p className="text-muted-foreground">
            Manage and monitor your marketing events
          </p>
        </div>
        <div className="flex gap-2">
          <Button variant="outline" size="sm">
            <Filter className="h-4 w-4 mr-2" />
            Filter
          </Button>
          <Button size="sm">
            <Plus className="h-4 w-4 mr-2" />
            New Event
          </Button>
        </div>
      </div>

      {/* Stats Card */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Calendar className="h-5 w-5" />
            Event Summary
          </CardTitle>
          <CardDescription>
            Overview of your marketing events
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid gap-4 md:grid-cols-4">
            <div className="text-center">
              <div className="text-2xl font-bold">{total}</div>
              <div className="text-sm text-muted-foreground">Total Events</div>
            </div>
            <div className="text-center">
              <div className="text-2xl font-bold text-green-600">
                {data.filter(e => e.event_status === 'active').length}
              </div>
              <div className="text-sm text-muted-foreground">Active</div>
            </div>
            <div className="text-center">
              <div className="text-2xl font-bold text-orange-600">
                {data.filter(e => e.event_status === 'inactive').length}
              </div>
              <div className="text-sm text-muted-foreground">Inactive</div>
            </div>
            <div className="text-center">
              <div className="text-2xl font-bold text-blue-600">
                {data.filter(e => e.event_status === 'completed').length}
              </div>
              <div className="text-sm text-muted-foreground">Completed</div>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Events Table */}
      {data.length > 0 ? (
        <EventsTable
          events={pagedEvents}
          page={page}
          pageSize={PAGE_SIZE}
          total={total}
          onPageChange={setPage}
          onEdit={handleEdit}
          onDelete={handleDelete}
          onClone={handleClone}
          onExecute={handleExecute}
        />
      ) : (
        <Card>
          <CardContent className="flex flex-col items-center justify-center py-12">
            <Calendar className="h-12 w-12 text-muted-foreground mb-4" />
            <h3 className="text-lg font-semibold mb-2">No events found</h3>
            <p className="text-muted-foreground text-center mb-4">
              Get started by creating your first marketing event.
            </p>
            <Button>
              <Plus className="h-4 w-4 mr-2" />
              Create Event
            </Button>
          </CardContent>
        </Card>
      )}
    </div>
  );
}


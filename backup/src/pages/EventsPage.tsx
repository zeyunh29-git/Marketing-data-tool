import { useEffect, useState } from "react";
import { EventsTable, EventRow } from "../components/dashboard/EventsTable";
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
  if (!data.length) return <div className="container">No events found.</div>;

  return (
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
  );
}


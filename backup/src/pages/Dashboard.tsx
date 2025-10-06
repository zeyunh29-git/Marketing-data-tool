import { useEffect, useState } from "react";
import { StatsCard } from "../components/dashboard/StatsCard";
import { EventsTable, EventRow } from "../components/dashboard/EventsTable";
import { Calendar, Users, CheckCircle, Upload } from "lucide-react";
import { api } from "../lib/api";

const PAGE_SIZE = 10;

export default function Dashboard() {
  const [stats, setStats] = useState({
    totalEvents: 0,
    totalMembers: 0,
    accumMembers: 0,
    pensionMembers: 0,
  });
  const [events, setEvents] = useState<EventRow[]>([]);
  const [page, setPage] = useState(1);
  const [busy, setBusy] = useState(true);
  const [err, setErr] = useState<string | null>(null);

  useEffect(() => {
    (async () => {
      try {
        setBusy(true);
        const [eventsData, totalEvents, totalMembers, accumMembers, pensionMembers] = await Promise.all([
          api.listEvents(),
          api.totalEvents(),
          api.totalMembers(),
          api.accumMembers(),
          api.pensionMembers(),
        ]);
        setEvents(eventsData);
        setStats({
          totalEvents: totalEvents.count,
          totalMembers: totalMembers.count,
          accumMembers: accumMembers.count,
          pensionMembers: pensionMembers.count,
        });
        setErr(null);
      } catch (e: any) {
        setErr(e.message || "Failed to load dashboard");
      } finally {
        setBusy(false);
      }
    })();
  }, []);

  const total = events.length;
  const pagedEvents = events.slice((page - 1) * PAGE_SIZE, page * PAGE_SIZE);

  // Action handlers (replace with real logic as needed)
  const handleEdit = (event: EventRow) => {
    alert(`Edit event: ${event.event_name}`);
  };
  const handleDelete = async (event: EventRow) => {
    if (window.confirm(`Delete event: ${event.event_name}?`)) {
      try {
        await api.deleteEvent(event.event_id);
        setEvents(events.filter(e => e.event_id !== event.event_id));
      } catch (e: any) {
        alert(e.message || "Failed to delete event");
      }
    }
  };
  const handleClone = async (event: EventRow) => {
    alert(`Clone event: ${event.event_name}`);
  };
  const handleExecute = async (event: EventRow) => {
    alert(`Execute event: ${event.event_name}`);
  };

  if (busy) return <div className="container">Loading dashboard…</div>;
  if (err) return (
    <div className="container" style={{ color: "#b91c1c", marginTop: 32 }}>
      <h2>Error loading dashboard</h2>
      <p>{err}</p>
      <button className="btn mt-4" onClick={() => window.location.reload()}>Retry</button>
    </div>
  );

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div>
        <h1 className="text-3xl font-bold">Dashboard</h1>
        <p className="text-muted-foreground">
          Overview of your marketing data automation platform
        </p>
      </div>
      {/* Stats Grid */}
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        <StatsCard
          title="Total Events"
          value={stats.totalEvents}
          changeType="positive"
          icon={Calendar}
        />
        <StatsCard
          title="Total Members"
          value={stats.totalMembers}
          changeType="positive"
          icon={Users}
          iconColor="text-success"
        />
        <StatsCard
          title="Accum Members"
          value={stats.accumMembers}
          changeType="neutral"
          icon={CheckCircle}
          iconColor="text-warning"
        />
        <StatsCard
          title="Pension Members"
          value={stats.pensionMembers}
          changeType="positive"
          icon={Upload}
          iconColor="text-primary"
        />
      </div>
      {/* Events Table */}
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
    </div>
  );
}

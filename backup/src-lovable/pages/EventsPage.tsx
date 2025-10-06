import { useEffect, useState } from "react";
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "../components/ui/card";
import { Badge } from "../components/ui/badge";
import { Button } from "../components/ui/button";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "../components/ui/table";
import { DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuLabel, DropdownMenuSeparator, DropdownMenuTrigger } from "../components/ui/dropdown-menu";
import { MoreHorizontal, Play, Copy, Edit, Trash2 } from "lucide-react";
import { api, type EventSummary } from "../lib/api";
import { cn } from "../lib/utils";

function getStatusBadge(status: string) {
  const variants: Record<string, any> = {
    draft: "secondary",
    approved: "default",
    uploaded: "outline",
    error: "destructive",
  };
  const labels: Record<string, string> = {
    draft: "Draft",
    approved: "Approved",
    uploaded: "Uploaded",
    error: "Error",
  };
  return (
    <Badge
      variant={variants[status] || "default"}
      className={cn(
        status === "approved" && "bg-success text-success-foreground",
        status === "uploaded" && "bg-primary text-primary-foreground"
      )}
    >
      {labels[status] || status}
    </Badge>
  );
}

export default function EventsPage() {
  const [data, setData] = useState<EventSummary[] | null>(null);
  const [err, setErr] = useState<string | null>(null);
  const [busy, setBusy] = useState(true);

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

  if (busy) return <div className="container">Loading events…</div>;
  if (err) return <div className="container" style={{ color: "#b91c1c" }}>{err}</div>;
  if (!data?.length) return <div className="container">No events found.</div>;

  return (
    <div className="space-y-6">
      <Card className="card-elevated">
        <CardHeader>
          <div className="flex items-center justify-between">
            <div>
              <CardTitle>Recent Events</CardTitle>
              <CardDescription>
                Manage your marketing campaigns and data events
              </CardDescription>
            </div>
            <Button>Create New Event</Button>
          </div>
        </CardHeader>
        <CardContent>
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Event Name</TableHead>
                <TableHead>Status</TableHead>
                <TableHead>Updated</TableHead>
                <TableHead className="w-[70px]"></TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {data.map((event) => (
                <TableRow key={event.event_id}>
                  <TableCell className="font-medium">{event.event_name}</TableCell>
                  <TableCell>{getStatusBadge(event.status ?? "")}</TableCell>
                  <TableCell className="text-muted-foreground">
                    {event.updated_at ? new Date(event.updated_at).toLocaleString() : "-"}
                  </TableCell>
                  <TableCell>
                    <DropdownMenu>
                      <DropdownMenuTrigger asChild>
                        <Button variant="ghost" className="h-8 w-8 p-0">
                          <MoreHorizontal className="h-4 w-4" />
                        </Button>
                      </DropdownMenuTrigger>
                      <DropdownMenuContent align="end">
                        <DropdownMenuLabel>Actions</DropdownMenuLabel>
                        <DropdownMenuItem>
                          <Play className="mr-2 h-4 w-4" />
                          Execute
                        </DropdownMenuItem>
                        <DropdownMenuItem>
                          <Copy className="mr-2 h-4 w-4" />
                          Clone
                        </DropdownMenuItem>
                        <DropdownMenuItem>
                          <Edit className="mr-2 h-4 w-4" />
                          Edit
                        </DropdownMenuItem>
                        <DropdownMenuSeparator />
                        <DropdownMenuItem className="text-destructive">
                          <Trash2 className="mr-2 h-4 w-4" />
                          Delete
                        </DropdownMenuItem>
                      </DropdownMenuContent>
                    </DropdownMenu>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </CardContent>
      </Card>
    </div>
  );
}

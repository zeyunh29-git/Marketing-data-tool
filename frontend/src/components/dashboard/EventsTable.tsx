import { Badge } from "../ui/badge";
import { Button } from "../ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "../ui/card";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "../ui/table";
import { DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuLabel, DropdownMenuSeparator, DropdownMenuTrigger } from "../ui/dropdown-menu";
import { MoreHorizontal, Play, Copy, Edit, Trash2 } from "lucide-react";
import { cn } from "../../lib/utils";
import { type EventSummary } from "../../lib/api";

export interface EventRow extends EventSummary {}

interface EventsTableProps {
  events: EventRow[];
  page: number;
  pageSize: number;
  total: number;
  onPageChange: (page: number) => void;
  onEdit: (event: EventRow) => void;
  onDelete: (event: EventRow) => void;
  onClone: (event: EventRow) => void;
  onExecute: (event: EventRow) => void;
}

function getStatusBadge(status: string | null) {
  const variants = {
    draft: "secondary",
    approved: "default",
    uploaded: "outline",
    error: "destructive",
    active: "default",
    inactive: "secondary",
    completed: "outline"
  } as const;
  const labels = {
    draft: "Draft",
    approved: "Approved",
    uploaded: "Uploaded",
    error: "Error",
    active: "Active",
    inactive: "Inactive",
    completed: "Completed"
  };
  return (
    <Badge
      variant={variants[status as keyof typeof variants] || "default"}
      className={cn(
        status === "approved" && "bg-success text-success-foreground",
        status === "uploaded" && "bg-primary text-primary-foreground",
        status === "active" && "bg-green-500 text-white",
        status === "completed" && "bg-blue-500 text-white"
      )}
    >
      {labels[status as keyof typeof labels] || status}
    </Badge>
  );
}

export function EventsTable({ events, page, pageSize, total, onPageChange, onEdit, onDelete, onClone, onExecute }: EventsTableProps) {
  const totalPages = Math.ceil(total / pageSize);
  return (
    <Card className="card-elevated">
      <CardHeader>
        <div className="flex items-center justify-between">
          <div>
            <CardTitle>Marketing Events</CardTitle>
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
              <TableHead>Event ID</TableHead>
              <TableHead>Category</TableHead>
              <TableHead>Event Name</TableHead>
              <TableHead>Email Date</TableHead>
              <TableHead>Start Date</TableHead>
              <TableHead>End Date</TableHead>
              <TableHead>Owner</TableHead>
              <TableHead>Status</TableHead>
              <TableHead className="w-[70px]"></TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {events.map((event) => (
              <TableRow key={event.event_Id}>
                <TableCell className="font-mono text-sm">{event.event_Id}</TableCell>
                <TableCell>{event.event_category}</TableCell>
                <TableCell className="font-medium">{event.event_name}</TableCell>
                <TableCell className="text-muted-foreground">
                  {event.email_date ? new Date(event.email_date).toLocaleDateString() : "-"}
                </TableCell>
                <TableCell className="text-muted-foreground">
                  {event.event_startdate ? new Date(event.event_startdate).toLocaleDateString() : "-"}
                </TableCell>
                <TableCell className="text-muted-foreground">
                  {event.event_enddate ? new Date(event.event_enddate).toLocaleDateString() : "-"}
                </TableCell>
                <TableCell>{event.owner}</TableCell>
                <TableCell>{getStatusBadge(event.event_status)}</TableCell>
                <TableCell>
                  <DropdownMenu>
                    <DropdownMenuTrigger asChild>
                      <Button variant="ghost" className="h-8 w-8 p-0">
                        <MoreHorizontal className="h-4 w-4" />
                      </Button>
                    </DropdownMenuTrigger>
                    <DropdownMenuContent align="end">
                      <DropdownMenuLabel>Actions</DropdownMenuLabel>
                      <DropdownMenuItem onClick={() => onExecute(event)}>
                        <Play className="mr-2 h-4 w-4" />
                        Execute
                      </DropdownMenuItem>
                      <DropdownMenuItem onClick={() => onClone(event)}>
                        <Copy className="mr-2 h-4 w-4" />
                        Clone
                      </DropdownMenuItem>
                      <DropdownMenuItem onClick={() => onEdit(event)}>
                        <Edit className="mr-2 h-4 w-4" />
                        Edit
                      </DropdownMenuItem>
                      <DropdownMenuSeparator />
                      <DropdownMenuItem className="text-destructive" onClick={() => onDelete(event)}>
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
        {/* Paging Controls */}
        <div className="flex justify-end mt-4 gap-2">
          <Button disabled={page === 1} onClick={() => onPageChange(page - 1)}>
            Previous
          </Button>
          <span className="self-center">Page {page} of {totalPages}</span>
          <Button disabled={page === totalPages} onClick={() => onPageChange(page + 1)}>
            Next
          </Button>
        </div>
      </CardContent>
    </Card>
  );
}
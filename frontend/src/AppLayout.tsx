// src/AppLayout.tsx
import React from "react";
import { NavLink, Outlet } from "react-router-dom";

const nav = [
  { to: "/dashboard", label: "Dashboard" },
  { to: "/events", label: "Events" },
  { to: "/reports", label: "Reports" },
  { to: "/data-execution", label: "Data Execution" },
  { to: "/mailchimp", label: "Mailchimp Console" },
  // { to: "/login", label: "Login" }, // usually not in the main nav
];

export default function AppLayout() {
  return (
    <div className="min-h-screen flex bg-neutral-50">
      {/* Sidebar */}
      <aside className="w-64 bg-white border-r border-neutral-200">
        <div className="px-4 py-4 text-lg font-semibold">My App</div>
        <nav className="px-2 pb-4 space-y-1">
          {nav.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              className={({ isActive }) =>
                [
                  "block px-3 py-2 rounded-md",
                  isActive
                    ? "bg-neutral-100 text-neutral-900 font-medium"
                    : "text-neutral-700 hover:bg-neutral-50",
                ].join(" ")
              }
              end={item.to === "/dashboard"}
            >
              {item.label}
            </NavLink>
          ))}
        </nav>
      </aside>

      {/* Main content */}
      <main className="flex-1">
        {/* Optional top bar */}
        <header className="h-12 border-b border-neutral-200 bg-white flex items-center px-4">
          {/* put breadcrumbs / user menu here */}
        </header>

        <section className="p-4">
          <Outlet /> {/* <-- renders the current page */}
        </section>
      </main>
    </div>
  );
}

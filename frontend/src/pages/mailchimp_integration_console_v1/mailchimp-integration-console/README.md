# Mailchimp Integration Console (Component-Only)

This zip contains a **React + TypeScript** component ready to drop into an existing **Next.js/Vite + Tailwind + shadcn/ui** project.

> If you already have a Lovable AI + Node API + Python executor stack, just place the component at `src/components/MailchimpIntegrationConsole.tsx` and import it in your page.

## Files
- `src/components/MailchimpIntegrationConsole.tsx` — the UI with 4 tabs: **Dashboard**, **Status & Sync**, **Data Loading**, **Settings**.

## Peer dependencies
Install (or confirm) these packages in your app:
```bash
npm i framer-motion recharts lucide-react
# shadcn/ui + radix must already be set up (tabs, card, button, input, etc.)
```

## Using the component
```tsx
// app/page.tsx (Next.js) or src/App.tsx (Vite)
import dynamic from "next/dynamic";
const MailchimpIntegrationConsole = dynamic(() => import("@/components/MailchimpIntegrationConsole"), { ssr: false });
// or: import MailchimpIntegrationConsole from "@/components/MailchimpIntegrationConsole";

export default function Page() {
  return <MailchimpIntegrationConsole />;
}
```

## Expected backend endpoints
- `POST /api/mailchimp/secrets` — save `apiKey`, `serverPrefix` to your secrets store
- `POST /api/mailchimp/webhooks/register` — register `webhookUrl` (subscribe, unsubscribe, clean, profile)
- `POST /api/mailchimp/sync` — trigger sync `{ audienceId, dryRun, includeSMS }`
- `POST /api/mailchimp/upload-subscribers` — import CSV with column mappings → queue jobs
- `GET /api/mailchimp/runs` — recent runs for dashboard

> The component currently uses mocked data and `alert()` placeholders. Wire the buttons to your API by replacing the `fakeNetwork()` calls and the `alert()`s.

## Notes
- UI imports like `@/components/ui/tabs` assume **shadcn/ui** is installed and your tsconfig has `paths` set for the `@` alias.
- The CSV upload preview supports `.csv` at the moment. XLSX can be added via `xlsx` library if needed.
- The donut & line charts use **recharts**. No custom colors are set; they will follow your theme.

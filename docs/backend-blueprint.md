# Backend reconstruction blueprint

This is a proposed implementation, inferred from the public compiled frontend and the proposal. It is not recovered vendor backend source. Paths in api-contract-inventory.json are static references, not proof that the vendor implements them correctly. All business behavior needs acceptance criteria and tests.

## What the client establishes

- React frontend, split into lazy-loaded JavaScript modules. The entry bundle contains a route registry; shared modules contain enumerations, validation and money helpers.
- Same-origin JSON requests under /api; authentication routes under /api/auth. The client sends an x-pe-build header and credentials with requests.
- Error responses use an error/code field. The client distinguishes conflicts, validation failures, authorization failures and session expiration.
- List endpoints use cursor pagination with nextCursor. Several detail and mutation responses wrap the entity rather than returning a bare record.
- Mutations frequently send expectedUpdatedAt, indicating optimistic concurrency checks are required.
- Money fields use integer fils. Quantities use integer thousandths. Avoid binary floating-point currency arithmetic.
- Notifications and WebSocket events under /api/realtime invalidate cached queries. IndexedDB and service-worker caching exist in the frontend; neither is a backend.

## Domain model to implement

| Domain | Proposed entities | Required behavior |
|---|---|---|
| Identity | User, session, role/permission, team, agent profile | Authenticate, authorize each request, manage sessions, enforce own/team/all scopes and audit sensitive actions |
| CRM | Contact, lead, activity, assignment, task, viewing, saved view, import batch | Deduplicate, validate phone/contact data, route leads, preserve stage and assignment history |
| Inventory | Developer, project, unit, inventory feed, sync run, website publication snapshot | Feed contracts and publishing flow are requirements from the proposal; dedicated client implementation was not identified in the inspected route registry |
| Conversations | Conversation, message, attachment, draft, handoff, quick reply, approved template | Idempotent inbound messages, sender/window checks, delivery state, human control and reliable attachment access |
| Sales | Deal, booking, buyer/seller relation, booking money entry, commission payee/split/payout | Enforce allowed stage transitions and ownership, prevent duplicate bookings and over-allocation, support auditable reversals |
| Finance | Billing party, invoice/line, credit note, payment/allocation, account, journal/line, period | Balance journals atomically, immutable issued documents, sequential numbering, tax rounding, payment allocation and reversals |
| Expenses/banking | Expense, approval, receipt, bank account, statement/line, reconciliation match, recurring expense | Preserve source documents, validate totals, block duplicate imports, prevent double matching and self-approval where applicable |
| HR | Employee, pay components, identity document, leave request/balance, holiday, payroll run/line, WPS export, gratuity calculation | Define calculation rules with business owners, approvals and locked periods; retain export/version history |
| AI and operations | Provider config, usage/cost record, proposed action, job run, integration outbox, audit/error event | Encrypted secrets, per-feature limits, explicit action confirmation, bounded retries, idempotency and redacted diagnostics |

## Implementation sequence

1. Preserve the captured frontend unchanged and document contracts. Serve it locally using synthetic read fixtures. Unsupported routes must remain explicit errors rather than silently pretending to work.
2. Implement a development backend with schema migrations, synthetic seeds, real sessions, server-side permissions, validation, audit logging and contract tests. Replace inspection fixtures deliberately.
3. Complete contacts, leads, tasks, viewings, routing and history; trace a representative lead end to end.
4. Implement inventory and website contracts from the signed requirements. Design missing interfaces separately; they cannot be assumed to exist in the captured frontend.
5. Implement deals/bookings/commissions and the accounting core. Test monetary conservation, balanced journals, concurrent updates, partial payments, credits and reversals before enabling finance writes.
6. Implement HR/payroll/WPS/gratuity after agreeing calculation examples and required export format. Test approved payroll immutability and correction workflows.
7. Add sandbox integrations and job/outbox workers. Connect WhatsApp, email, portals and AI independently, with replay/idempotency tests and observable failures.
8. Add production deployment, backup/restore drills, permission tests, security review, operational documentation and acceptance evidence.

## Decisions still needed

- Definitive requirements and workflow priorities; exact inventory providers and integration access.
- Backend runtime/database/hosting and eventual deployment-account ownership. The inspection harness deliberately uses only Python's standard library and is not the production architecture decision.
- Invoice/commission/payroll/tax rules, approvals and examples approved by the business/accounting owners.
- Retention, backup targets, role boundaries, secrets management and document access.
- A maintainable frontend source plan: the captured files are build outputs, not original component/TypeScript source or a normal editable application project.

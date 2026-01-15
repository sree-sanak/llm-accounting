# spec.md — Multi-Vendor AI Cost Attribution Demo (x402-style receipts)

## Goal

Show a believable end-to-end story for a company that calls multiple LLM providers and models in one “job” and needs:

- Accurate cost attribution per **request**, **task**, **job**, and **customer**
- A unified view across vendors (OpenAI, Anthropic, Google, aggregators like OpenRouter)
- Near-zero integration overhead (no big rewrite)

The demo should feel like:

> “We finally know our unit economics per workflow, even with model routing.”

---

## Demo Narrative

A customer runs an AI workflow for an end-user:

- A single **Job** is composed of multiple **Tasks**
- Each task may call a different **Provider** and **Model**
- Some tasks can have retries or fallbacks

The product intercepts calls via a proxy or SDK, emits **usage receipts**, and produces a **cost breakdown**.

---

## Non-Goals

- Perfect accuracy to real vendor billing edge cases (fine to mock)
- Production-grade security
- Onchain settlement (optional, mock it)
- Building a full observability platform

---

## Personas

1. **Engineer (Integrator)**
   - Wants minimal code change
   - Wants request IDs, traces, receipts
2. **Finance / Ops**
   - Wants cost by customer and feature
   - Wants margin visibility
3. **PM / Founder**
   - Wants “which feature is killing margin?”
   - Wants alerts and budgets

---

## Demo Scope

### What you will build

- A small sample app that simulates a SaaS AI feature
- A lightweight “AI Gateway” that forwards requests to multiple vendors (or mocks them)
- Receipt generation + storage
- A dashboard with cost breakdown by:
  - Customer
  - Job / Workflow
  - Task
  - Provider / Model
  - Time

### What you can mock

- Vendor calls and responses
- Token counts (or estimate)
- Pricing tables
- Settlement

---

## Architecture Overview

### Components

1. **Demo Client App**

   - Triggers a workflow (Job)
   - Assigns `customer_id`, `job_id`, `task_id`
   - Calls the AI Gateway instead of vendors directly

2. **AI Gateway (Proxy)**

   - Single endpoint: `/v1/ai`
   - Accepts a request that includes vendor/model selection
   - Forwards to the vendor API (or mock adapter)
   - Records usage metadata
   - Returns response immediately

3. **Vendor Adapters**

   - OpenAI adapter
   - Anthropic adapter
   - Google adapter (optional)
   - OpenRouter adapter (optional)
   - Mock adapters allowed

4. **Receipt Service**

   - Creates a **Usage Receipt** after completion
   - Stores receipts in a database (SQLite/Postgres) or flat JSON

5. **Dashboard**
   - Query receipts
   - Aggregate costs
   - Show per-customer and per-workflow unit economics

---

## Data Model

### Entities

#### Customer

- `customer_id` (string)
- `name` (string)
- `plan` (string, optional)
- `target_margin` (float, optional)

#### Job (Workflow Run)

- `job_id` (string)
- `customer_id` (string)
- `workflow_name` (string) e.g. `support_ticket_autopilot`
- `started_at`, `ended_at`
- `status` (success/fail)
- `tags` (json) e.g. `{ "region": "us", "tier": "pro" }`

#### Task

- `task_id` (string)
- `job_id` (string)
- `task_name` (string) e.g. `classify_intent`, `draft_reply`
- `attempt` (int)
- `provider` (string) e.g. `openai`
- `model` (string) e.g. `gpt-4.1-mini`
- `started_at`, `ended_at`
- `status` (success/fail)
- `fallback_of_task_id` (string, optional)

#### UsageReceipt (core)

Represents one billable model call.

Fields:

- `receipt_id` (string, UUID)
- `timestamp` (ISO)
- `customer_id`
- `job_id`
- `task_id`
- `provider`
- `model`
- `request_id` (string) stable id from gateway
- `input_tokens` (int, can be mocked)
- `output_tokens` (int, can be mocked)
- `unit_price` (json) `{ "input_per_1k": 0.15, "output_per_1k": 0.60, "currency": "USD" }` (example)
- `cost_usd` (float)
- `latency_ms` (int)
- `error` (string, optional)
- `signature` (string, optional mock) to imply “verifiable receipt”
- `metadata` (json) includes:
  - `feature` (string) e.g. `auto_reply`
  - `environment` (`prod`/`staging`)
  - `routing_reason` (string) e.g. `cheapest_under_quality_threshold`

---

## Public API Spec (Demo)

### 1) AI Gateway: Execute call

`POST /v1/ai`

Request body:

- `customer_id`
- `job_id`
- `workflow_name`
- `task_id`
- `task_name`
- `provider`
- `model`
- `messages` (or `prompt`)
- `max_output_tokens` (optional)
- `budget` (optional) e.g. `{ "max_cost_usd": 0.02 }`
- `metadata` (optional)

Response:

- `request_id`
- `provider`
- `model`
- `output` (text)
- `usage` (optional) tokens (can be estimated)
- `receipt_id` (optional: immediate or eventual)
- `cost_estimate_usd` (optional)

Notes:

- The response must return quickly.
- Receipt finalization can be async (demo can do sync for simplicity).

---

### 2) Receipts: list and filter

`GET /v1/receipts?customer_id=&job_id=&provider=&model=&from=&to=`

Response:

- array of `UsageReceipt`

---

### 3) Dashboard aggregates

`GET /v1/analytics/summary?group_by=customer|workflow|task|model&from=&to=`

Response:

- `group_by`
- `rows`: list of:
  - `key`
  - `calls`
  - `total_cost_usd`
  - `avg_cost_usd`
  - `p95_latency_ms` (optional)
  - `error_rate` (optional)

---

## Demo Workflow Scenarios

### Scenario A: “One job, three vendors”

Workflow: `support_ticket_autopilot`
Tasks:

1. `classify_intent` -> cheap model on Vendor A
2. `retrieve_policy` -> tool call (mock)
3. `draft_reply` -> stronger model on Vendor B
4. `safety_check` -> small model on Vendor C

Expected outcome:

- Dashboard shows total job cost and each task’s cost
- Shows breakdown across vendors/models

---

### Scenario B: “Fallback increases cost”

Workflow: `invoice_extraction`
Tasks:

1. `extract_fields` -> Vendor A model fails (simulate)
2. `extract_fields_retry` -> Vendor B model succeeds

Expected outcome:

- Job cost spikes due to fallback
- Dashboard shows error + retry chain and root cause

---

### Scenario C: “Customer-level margin story”

Two customers:

- Customer Alpha: mostly cheap calls
- Customer Beta: triggers more retries and heavier models

Expected outcome:

- Customer Beta has 3x cost per job
- Makes the “we didn’t know we were losing money” point

---

## UI Requirements (Simple but convincing)

### Page 1: Live Job Runner

- Dropdown: customer (Alpha/Beta)
- Dropdown: workflow (support_ticket_autopilot / invoice_extraction)
- Button: “Run job”
- Live timeline of tasks:
  - task name
  - provider/model
  - latency
  - cost
  - status

### Page 2: Receipts Explorer

- Filters: customer, job_id, provider, model, time range
- Table view:
  - timestamp
  - job_id / task
  - provider/model
  - tokens
  - cost
  - receipt_id
- Click receipt -> detail drawer (shows signature, metadata, request_id)

### Page 3: Cost Dashboard

- KPI cards:
  - total spend (range)
  - avg cost/job
  - top expensive workflows
  - most expensive customer
- Charts (basic):
  - Spend by provider/model
  - Spend by workflow
  - Cost per job distribution (optional)
- “Budget alerts” section (mock):
  - “Customer Beta exceeded $X/day”
  - “Workflow invoice_extraction cost increased 40%”

---

## Receipt Integrity (x402 flavor, still demo-friendly)

### Requirement

Each receipt should be “verifiable” in the story, without real blockchain.

### Implementation options (pick one)

1. **Mock signature**

   - `signature = HMAC(receipt_payload, demo_secret)`
   - Show “Verify” button in UI (checks HMAC)

2. **Hash chain**
   - Each new receipt includes `prev_receipt_hash`
   - Demo “tamper evident ledger”

Either is enough to communicate the primitive.

---

## Minimal Integration Story (critical)

### The pitch

“Change one endpoint. Add a couple IDs. Done.”

### Expected code change (demo copy)

Before:

- app calls OpenAI/Anthropic directly

After:

- app calls AI Gateway `/v1/ai`
- passes `customer_id`, `job_id`, `task_id`

Bonus:

- Provide a single middleware function:
  - `withJobContext(customer_id, workflow_name)(fn)`
  - automatically attaches IDs

---

## Pricing Table (Demo)

Hardcode a pricing map in the gateway:

- key: `provider:model`
- value: `{ input_per_1k, output_per_1k }`

Receipt cost formula:

- `cost_usd = (input_tokens/1000)*input_price + (output_tokens/1000)*output_price`

Token counts:

- Use real provider usage if available
- Else mock: derive from prompt length + output length

---

## Acceptance Criteria

The demo succeeds if a customer can:

1. Run a job that hits multiple vendors/models
2. See a per-task and per-job cost breakdown immediately
3. Filter receipts by customer/job/provider/model
4. Observe fallback behavior and how it impacts cost
5. Export receipts or summary to CSV

---

## Nice-to-Haves (if time)

- “What-if routing” toggle:
  - cheapest vs best quality
  - show cost delta
- Per-customer daily spend limit with soft alerts
- Trace view: waterfall chart of tasks

---

## Suggested Tech Stack (pick what’s easiest)

- Backend: Node/Express or Python/FastAPI
- Storage: SQLite
- Frontend: Next.js or simple React
- Charts: any basic chart lib
- Auth: none (demo)

---

## Demo Script (5 minutes)

1. Run workflow for Customer Alpha (multi-vendor)
2. Show job timeline with costs per task
3. Open receipts explorer, click a receipt, show “verifiable” signature
4. Run workflow for Customer Beta that triggers fallback
5. Show dashboard: Beta costs more, explain unit economics + margin story
6. Export CSV

---

## Future Hooks (optional slide at end)

- Replace mock signatures with real settlement
- Add real provider adapters + streaming
- Add “economic routing” and budget enforcement
- Integrate with billing (Stripe) and internal finance systems

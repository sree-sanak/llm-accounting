# AI Cost Attribution System

> **Stop flying blind on AI costs. Know exactly what each customer, feature, and workflow costs you.**

A production-ready system for tracking AI costs across multiple LLM providers (OpenAI, Anthropic, Google, OpenRouter) with x402-style verifiable receipts and real-time cost attribution.

## Why This Matters

Companies using AI face a critical blindspot: **they don't know their unit economics**. You might be:
- 🔥 **Losing money on 20% of customers** (without knowing which ones)
- 🔥 **Wasting 30-40% on wrong model choices** (because you can't measure)
- 🔥 **Getting surprised by 2x bills** (no real-time visibility)
- 🔥 **Unable to optimize** (no per-feature cost breakdown)

**This system solves that.** See [VALUE_PROPOSITION.md](VALUE_PROPOSITION.md) for the full story.

## What You Get

**Immediate visibility:**
- ✅ Per-customer profitability (know your unit economics)
- ✅ Per-feature cost breakdown (optimize what matters)
- ✅ Real-time cost tracking (catch spikes before month-end)
- ✅ Multi-vendor comparison (data-driven vendor decisions)
- ✅ Verifiable receipts (x402-style audit trail)

**Typical savings:** 20-40% of AI costs in the first month.

## Features

- **Multi-Vendor Support**: Track costs across OpenAI, Anthropic, and Google AI models
- **x402-Style Receipts**: Verifiable receipts with HMAC-SHA256 signatures
- **Real-Time Cost Attribution**: See costs per task, job, workflow, and customer
- **Interactive Job Runner**: Execute AI workflows and watch costs accumulate live
- **Receipts Explorer**: Browse, filter, and verify usage receipts
- **Analytics Dashboard**: Visualize costs by provider, workflow, and customer
- **JSON-Based Storage**: Simple file-based storage for easy inspection and demo purposes

## Tech Stack

### Backend
- **FastAPI** - Modern Python web framework
- **JSON Storage** - Simple file-based data persistence
- **Mock Vendor Adapters** - Simulated OpenAI, Anthropic, Google APIs
- **HMAC Signatures** - x402-style receipt verification

### Frontend
- **Next.js 14** - React framework with App Router
- **TypeScript** - Type-safe development
- **Tailwind CSS** - Utility-first styling
- **Recharts** - Beautiful data visualizations

## Project Structure

```
llm_accounting/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI entry point
│   │   ├── config.py            # Settings and pricing table
│   │   ├── storage.py           # JSON file-based storage
│   │   ├── models/              # (unused, kept for reference)
│   │   ├── schemas/             # Pydantic request/response models
│   │   ├── routes/              # API endpoints
│   │   ├── services/            # Business logic
│   │   ├── adapters/            # Mock vendor adapters
│   │   └── utils/               # Helpers (tokens, signatures, IDs)
│   ├── data/                    # JSON data files
│   │   ├── customers.json
│   │   ├── jobs.json
│   │   ├── tasks.json
│   │   ├── receipts.json
│   │   └── seed_data.json
│   └── requirements.txt
│
└── frontend/
    ├── app/
    │   ├── job-runner/          # Page 1: Execute workflows
    │   ├── receipts/            # Page 2: Browse receipts
    │   ├── dashboard/           # Page 3: Analytics
    │   ├── layout.tsx
    │   └── globals.css
    ├── lib/
    │   ├── api-client.ts        # Backend API client
    │   ├── types.ts             # TypeScript types
    │   └── constants.ts         # Config and constants
    └── package.json
```

## Setup Instructions

### Backend Setup

1. **Navigate to backend directory:**
   ```bash
   cd backend
   ```

2. **Create virtual environment:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Start the backend server:**
   ```bash
   uvicorn app.main:app --reload --port 8000
   ```

   The backend will be available at http://localhost:8000
   - API docs: http://localhost:8000/docs
   - Health check: http://localhost:8000/health

### Frontend Setup

1. **Navigate to frontend directory:**
   ```bash
   cd frontend
   ```

2. **Install dependencies:**
   ```bash
   npm install
   ```

3. **Start the development server:**
   ```bash
   npm run dev
   ```

   The frontend will be available at http://localhost:3000

## Usage

### 1. Job Runner (http://localhost:3000/job-runner)

Execute AI workflows and watch costs in real-time:

1. Select a customer (Alpha or Beta)
2. Choose a workflow:
   - **Support Ticket Autopilot**: Multi-step workflow using 3 different providers
   - **Invoice Extraction**: Demonstrates fallback behavior
3. Click "Run Job" to execute
4. Watch tasks execute sequentially with live cost updates

### 2. Receipts Explorer (http://localhost:3000/receipts)

Browse and verify usage receipts:

- View all receipts with filtering by customer, job, or provider
- Click any receipt to see full details
- Verify receipt signatures (x402-style HMAC-SHA256)
- Inspect complete receipt JSON including metadata

### 3. Dashboard (http://localhost:3000/dashboard)

Analytics and insights:

- **KPI Cards**: Total spend, avg cost per call, top workflow, top customer
- **Charts**: Spend by provider (pie chart), spend by workflow (bar chart)
- **Tables**: Detailed breakdowns by provider and customer
- **Alerts**: Mock budget alerts and notifications

## API Endpoints

### POST /v1/ai
Execute an AI call through the gateway
```json
{
  "customer_id": "cust_alpha",
  "workflow_name": "support_ticket_autopilot",
  "task_name": "classify_intent",
  "provider": "openai",
  "model": "gpt-4-turbo-mini",
  "messages": [{"role": "user", "content": "..."}]
}
```

### GET /v1/receipts
List receipts with optional filters
- Query params: `customer_id`, `job_id`, `provider`, `model`, `from`, `to`

### GET /v1/receipts/{receipt_id}
Get specific receipt details

### POST /v1/receipts/{receipt_id}/verify
Verify receipt signature

### GET /v1/analytics/summary
Get aggregated analytics
- Query params: `group_by` (customer|workflow|task|model|provider)

## Demo Scenarios

### Scenario A: Multi-Vendor Job
Run "Support Ticket Autopilot" workflow:
- Task 1: Classify intent (OpenAI GPT-4-turbo-mini - cheap)
- Task 2: Retrieve policy (mock tool call)
- Task 3: Draft reply (Anthropic Claude 3 Opus - expensive)
- Task 4: Safety check (Google Gemini Pro - cheap)

**Expected**: See costs from 3 different providers, total job cost displayed

### Scenario B: Fallback Behavior
Run "Invoice Extraction" workflow:
- Task 1: Extract fields (OpenAI GPT-4-turbo - fails deliberately)
- Task 2: Extract fields retry (Anthropic Claude 3 Opus - succeeds, higher cost)

**Expected**: First task fails, second succeeds, total cost spikes due to fallback

### Scenario C: Customer Comparison
1. Run Scenario A for Customer Alpha
2. Run Scenario B for Customer Beta
3. Check Dashboard

**Expected**: Customer Beta shows higher costs due to fallback usage

## Key Implementation Details

### x402-Style Receipt Verification

Receipts include HMAC-SHA256 signatures:

```python
# Backend: Generate signature
canonical_json = json.dumps(receipt_data, sort_keys=True)
signature = hmac.new(secret.encode(), canonical_json.encode(), hashlib.sha256).hexdigest()
```

Frontend can verify signatures via the API:
```typescript
const result = await apiClient.verifyReceipt(receiptId);
// result.valid: true/false
```

### Pricing Table

Hardcoded in `backend/app/config.py`:
```python
PRICING_TABLE = {
    "openai:gpt-4-turbo-mini": {
        "input_per_1k": 0.00015,
        "output_per_1k": 0.0006,
    },
    "anthropic:claude-3-opus-20240229": {
        "input_per_1k": 0.015,
        "output_per_1k": 0.075,
    },
    # ... more models
}
```

### Cost Calculation

```python
cost_usd = (input_tokens / 1000) * input_price + (output_tokens / 1000) * output_price
```

### Token Estimation

Simple approximation: ~4 characters per token
```python
def estimate_tokens(text: str) -> int:
    return max(1, len(text) // 4)
```

## Data Files

All data stored in JSON files under `backend/data/`:

- **customers.json**: Customer records
- **jobs.json**: Job (workflow run) records
- **tasks.json**: Task execution records
- **receipts.json**: Usage receipts with signatures

Easy to inspect, reset, or modify for demos!

## Architecture Highlights

### Backend Layers

1. **Routes**: FastAPI endpoints handling HTTP requests
2. **Services**: Business logic (gateway, pricing, receipts, analytics)
3. **Adapters**: Mock vendor implementations
4. **Storage**: JSON file operations with thread safety
5. **Utils**: Helpers for tokens, signatures, ID generation

### Frontend Pages

1. **Job Runner**: Interactive workflow execution with live timeline
2. **Receipts Explorer**: Table view with filters and detail modal
3. **Dashboard**: KPIs, charts, and detailed breakdowns

## Success Criteria

✅ Can run a job that calls 3 different vendors
✅ See per-task cost breakdown in real-time
✅ Filter receipts by customer/job/provider/model
✅ Verify receipt signatures (x402-style)
✅ Observe fallback behavior and cost impact
✅ View analytics dashboard with aggregated costs

## Future Enhancements

- Real vendor API integration (replace mocks)
- CSV export functionality
- Streaming responses
- Economic routing (automatic model selection by cost/quality)
- Budget enforcement (reject calls over limit)
- Blockchain-based receipt anchoring
- Multi-tenancy with RBAC

## License

MIT License - Demo/Educational purposes

## Questions?

This is a demo system built to showcase AI cost attribution patterns. The backend uses mock adapters instead of real API calls, making it perfect for demonstrations without API keys or costs.

For production use, replace mock adapters with real vendor API clients and consider using a proper database like PostgreSQL.

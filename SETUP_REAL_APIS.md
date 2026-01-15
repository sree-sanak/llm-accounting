# Setting Up Real API Keys

This guide explains how to switch from mock adapters to real vendor APIs.

## Quick Start

1. **Copy the example environment file:**
   ```bash
   cd backend
   cp .env.example .env
   ```

2. **Add your API keys to `.env`:**
   ```bash
   # Edit .env and add your keys
   OPENAI_API_KEY=sk-proj-...
   ANTHROPIC_API_KEY=sk-ant-...
   GOOGLE_API_KEY=AIza...
   ```

3. **Restart the backend server:**
   ```bash
   # Kill the existing server (Ctrl+C if running in foreground)
   # Or if running in background:
   pkill -f "uvicorn app.main:app"

   # Start again - it will automatically load .env
   uvicorn app.main:app --reload --port 8000
   ```

That's it! The system will now use real APIs instead of mocks.

## How It Works

### Automatic Detection

The system automatically detects whether to use real APIs:

```python
# In config.py
USE_MOCK_ADAPTERS = not (OPENAI_API_KEY or ANTHROPIC_API_KEY or GOOGLE_API_KEY)
```

- **If ANY API key is provided** → Uses real APIs for that vendor
- **If NO API keys** → Falls back to mock adapters
- **Mixed mode supported** → Can use real OpenAI + mock Anthropic, etc.

### Per-Vendor Behavior

Each adapter checks its own API key:

- **OpenAI Adapter**: Uses `OPENAI_API_KEY` if available, otherwise mocks
- **Anthropic Adapter**: Uses `ANTHROPIC_API_KEY` if available, otherwise mocks
- **Google Adapter**: Uses `GOOGLE_API_KEY` if available, otherwise mocks

## Getting API Keys

### OpenAI API Key

1. Go to https://platform.openai.com/api-keys
2. Sign in or create an account
3. Click "Create new secret key"
4. Copy the key (starts with `sk-proj-...` or `sk-...`)
5. Add to `.env`: `OPENAI_API_KEY=sk-proj-...`

**Models used:**
- `gpt-4-turbo` - More capable, higher cost
- `gpt-4-turbo-mini` - Faster, cheaper (used for intent classification)

### Anthropic API Key

1. Go to https://console.anthropic.com/
2. Sign in or create an account
3. Navigate to "API Keys" section
4. Create a new key
5. Copy the key (starts with `sk-ant-...`)
6. Add to `.env`: `ANTHROPIC_API_KEY=sk-ant-...`

**Models used:**
- `claude-3-opus-20240229` - Most capable Claude model (used for drafting replies, fallbacks)
- `claude-3-sonnet-20240229` - Balanced option
- `claude-3-haiku-20240307` - Fastest and cheapest

### Google API Key

1. Go to https://aistudio.google.com/app/apikey
2. Sign in with Google account
3. Click "Create API Key"
4. Copy the key (starts with `AIza...`)
5. Add to `.env`: `GOOGLE_API_KEY=AIza...`

**Models used:**
- `gemini-pro` - General purpose model (used for safety checks)
- `gemini-pro-vision` - Vision capabilities

## Cost Considerations

### Typical Costs Per Demo Run

**Support Ticket Autopilot workflow:**
- Task 1 (classify_intent): ~$0.00001 (OpenAI GPT-4-turbo-mini)
- Task 2 (retrieve_policy): $0 (mock tool call)
- Task 3 (draft_reply): ~$0.002-0.003 (Anthropic Claude Opus)
- Task 4 (safety_check): ~$0.00001 (Google Gemini Pro)
- **Total: ~$0.002-0.003 per run**

**Invoice Extraction workflow (with fallback):**
- Task 1 (extract_fields): ~$0.0001 (OpenAI GPT-4-turbo) - FAILS
- Task 2 (extract_fields_retry): ~$0.002-0.003 (Anthropic Claude Opus)
- **Total: ~$0.002-0.003 per run**

### Cost Optimization Tips

1. **Start with small tests**: Run one workflow to verify everything works
2. **Use cheaper models for simple tasks**:
   - `gpt-4-turbo-mini` instead of `gpt-4-turbo`
   - `claude-3-haiku` instead of `claude-3-opus`
3. **Limit max_tokens**: Set lower limits for shorter responses
4. **Monitor costs**: Use the dashboard to track spending

## Pricing Table

Our system uses these rates (as of January 2024):

| Provider | Model | Input (per 1K tokens) | Output (per 1K tokens) |
|----------|-------|----------------------|------------------------|
| OpenAI | gpt-4-turbo | $0.01 | $0.03 |
| OpenAI | gpt-4-turbo-mini | $0.00015 | $0.0006 |
| Anthropic | claude-3-opus | $0.015 | $0.075 |
| Anthropic | claude-3-sonnet | $0.003 | $0.015 |
| Anthropic | claude-3-haiku | $0.00025 | $0.00125 |
| Google | gemini-pro | $0.00025 | $0.0005 |

These are hardcoded in `backend/app/config.py` for the demo.

## Testing Real APIs

### Test Script

Run this to verify your APIs work:

```bash
cd backend
python3 test_real_apis.py
```

This will:
1. Check which API keys are configured
2. Make a simple test call to each configured vendor
3. Display token usage and costs
4. Verify receipt generation

### Manual Testing via UI

1. Open http://localhost:3000/job-runner
2. Select "Customer Alpha"
3. Select "Support Ticket Autopilot"
4. Click "Run Job"
5. Watch real API calls execute with actual latencies
6. See real token counts and costs

### Expected Differences from Mocks

**Real APIs:**
- ✅ Actual responses from AI models (not pre-scripted)
- ✅ Real token counts (not estimated)
- ✅ Realistic latencies (200ms-3000ms depending on model)
- ✅ Actual costs charged to your account
- ✅ Real error handling (rate limits, API errors)

**Mock Adapters:**
- 🔵 Pre-scripted responses
- 🔵 Estimated token counts (~4 chars/token)
- 🔵 Simulated latencies (200-1000ms)
- 🔵 No actual costs
- 🔵 Simulated failures only when configured

## Troubleshooting

### "Mock adapters are still being used"

**Check:**
1. Are your API keys in `.env`?
2. Did you restart the backend server?
3. Check logs: The server prints "Using mock adapters" or "Using real APIs" on startup

### "API error: 401 Unauthorized"

**Solutions:**
- Verify your API key is correct
- Check the key hasn't expired
- Ensure the key has proper permissions

### "API error: 429 Rate limit"

**Solutions:**
- Wait a few seconds and try again
- Check your account's rate limits
- Consider upgrading your API tier

### "API error: Insufficient credits"

**Solutions:**
- Add credits to your API account
- Check your billing settings
- Verify payment method is valid

## Mixed Mode (Advanced)

You can use real APIs for some vendors and mocks for others:

```bash
# .env
OPENAI_API_KEY=sk-proj-...
# ANTHROPIC_API_KEY not set - will use mock
# GOOGLE_API_KEY not set - will use mock
```

This is useful for:
- Testing one vendor at a time
- Saving costs by mocking expensive models
- Development when you only have some API keys

## Switching Back to Mocks

To go back to mock mode:

1. **Option 1: Remove API keys from `.env`:**
   ```bash
   # Comment out or remove all API keys
   # OPENAI_API_KEY=...
   # ANTHROPIC_API_KEY=...
   # GOOGLE_API_KEY=...
   ```

2. **Option 2: Delete `.env` file:**
   ```bash
   rm .env
   ```

3. **Restart the server**

The system will automatically fall back to mock adapters.

## Environment Variables Reference

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `OPENAI_API_KEY` | No | `""` | OpenAI API key for real calls |
| `ANTHROPIC_API_KEY` | No | `""` | Anthropic API key for real calls |
| `GOOGLE_API_KEY` | No | `""` | Google AI API key for real calls |
| `HMAC_SECRET` | No | `"demo-secret-key-change-in-production"` | Secret for receipt signatures |

## Security Notes

- ⚠️ Never commit `.env` to git (it's in `.gitignore`)
- ⚠️ Don't share API keys publicly
- ⚠️ Rotate keys if exposed
- ⚠️ Use read-only keys if available
- ⚠️ Set up billing alerts in vendor dashboards

## Support

If you encounter issues:

1. Check backend logs for error messages
2. Verify API key format and permissions
3. Test API keys directly with vendor's docs
4. Check vendor status pages for outages

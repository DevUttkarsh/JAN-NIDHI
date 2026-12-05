---
name: composio
description: >-
  Guides integration of 2,000+ SaaS tools (GitHub, Slack, Gmail, Notion, Jira, etc.)
  with managed OAuth/API key auth, user-scoped sessions, framework connectors,
  Universal CLI, and Composio MCP Gateway (composio.dev). Use this skill when building
  agents that need authenticated third-party app actions.
---

# Composio Agent Toolkits & Auth (`composio.dev`)

Use Composio (`composio.dev`) to give AI agents and coding harnesses authenticated access to 2,000+ SaaS apps with managed OAuth, API keys, token refreshes, and scopes.

## 1. Installation & Environment

Use the modern SDK packages (`composio-core` on PyPI is legacy v1):
- **TypeScript** (requires ESM `"type": "module"` in `package.json` and Node.js 22+):
  ```bash
  npm install @composio/core
  ```
- **Python** (requires Python 3.11–3.15):
  ```bash
  pip install composio python-dotenv
  ```

Configure `.env`:
```env
COMPOSIO_API_KEY=your_composio_api_key
```

## 2. User-Scoped Sessions & Direct Execution

A Composio **Session** scopes tool discovery, execution, and connected accounts to a specific `user_id`. Save `session.sessionId` / `session.session_id` across multi-turn conversations rather than recreating sessions.

### TypeScript (`@composio/core`)
```typescript
import { Composio } from '@composio/core';

const composio = new Composio({
  apiKey: process.env.COMPOSIO_API_KEY,
});

// Session-based tool loading for an agent
const session = await composio.create('user_123');
const tools = await session.tools();
console.log('Session ID:', session.sessionId);

// Direct programmatic tool execution
const result = await composio.tools.execute({
  action: 'GMAIL_SEND_EMAIL',
  userId: 'user_123',
  arguments: {
    recipient: 'example@gmail.com',
    subject: 'Hello from Composio',
    body: 'Testing direct tool execution.',
  },
});
```

### Python (`composio`)
```python
import os
from dotenv import load_dotenv
from composio import Composio

load_dotenv()
composio = Composio(api_key=os.getenv("COMPOSIO_API_KEY"))

session = composio.sessions.create(user_id="user_123")
tools = session.tools()
print("Session ID:", session.session_id)
```

## 3. Auth Configs, MCP Gateway & Frameworks

- **`authConfig`**: Defines the auth blueprint (OAuth2 client ID/secret, API key, scopes) for a toolkit; authenticating a user creates a **Connected Account** bound to their `user_id`.
- **Composio MCP Gateway**: Exposes Composio toolkits over MCP so MCP clients can discover and invoke tools dynamically without custom glue code.
- **Universal CLI**: Lets coding agents search tools, manage app connections, and run actions from the terminal.
- **Framework Connectors**: Native providers exist for LangChain/LangGraph, CrewAI, LlamaIndex, AutoGen, OpenAI Agents SDK, Google GenAI/ADK, and Mastra.

## 4. Official Documentation

- Docs portal: `https://docs.composio.dev`
- Agent routing map: `https://docs.composio.dev/llms.txt`

## Verification

1. Verify `COMPOSIO_API_KEY` is set in `.env` and ESM (`"type": "module"`) + Node 22+ (or Python 3.11–3.15) match SDK requirements.
2. Create a test session for a sample `user_id`, confirm `session.tools()` returns schemas, and verify the target `authConfig` / Connected Account is active before executing write actions.

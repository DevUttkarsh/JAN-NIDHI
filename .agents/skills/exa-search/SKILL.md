---
name: exa-search
description: >-
  Guides AI-native semantic web search, URL content extraction, cited answer
  synthesis, and MCP integration using Exa (exa.ai). Use this skill when building
  RAG pipelines, deep-research agents, or search features with exa-js, exa_py,
  or the Exa MCP server.
---

# Exa AI Search & Retrieval (`exa.ai`)

Use Exa (`exa.ai`) for neural/hybrid web search, clean URL content retrieval, and cited LLM answer synthesis.

## 1. Installation & Authentication

Set `EXA_API_KEY` in `.env` (available from `exa.ai`).

- **TypeScript / Node.js**:
  ```bash
  npm install exa-js
  # or: pnpm add exa-js
  ```
- **Python**:
  ```bash
  pip install exa_py
  ```

## 2. Core SDK Workflows (Python `exa_py`)

```python
import os
from exa_py import Exa

exa = Exa(api_key=os.getenv("EXA_API_KEY"))

# 1. Semantic Search with token-efficient highlights
search_res = exa.search(
    "recent techniques for improving retrieval in RAG systems",
    type="auto",
    contents={"highlights": True},
)

# 2. Fetch clean contents for known URLs (highlights=True or text=True)
contents_res = exa.get_contents(
    ["https://example.com/article"],
    highlights=True,
)

# 3. Synthesize a direct answer with inline citations
answer_res = exa.answer("What is the state of AI agents in healthcare?")
print(answer_res.answer)
for citation in answer_res.citations:
    print(citation["url"])
```

- Prefer `highlights: True` over full `text: True` in agent/RAG loops to conserve context tokens.

## 3. Exa MCP Server

- **Hosted endpoint**: `https://mcp.exa.ai/mcp`
- **Repository**: `https://github.com/exa-labs/exa-mcp-server`
- **Default tools**: `web_search_exa`, `web_fetch_exa`
- **Opt-in tools** (via `?tools=...` query parameter): `web_search_advanced_exa`, `agent_run`
- **Auth**: Supports anonymous rate-limited free tier, `x-api-key` header, or `?exaApiKey=...`.

## 4. LLM-Ready Documentation

- Site index: `https://exa.ai/llms.txt`
- Docs index: `https://exa.ai/docs/llms.txt`
- Full docs corpus: `https://exa.ai/docs/llms-full.txt`
- Individual doc pages in Markdown: append `.md` to any Exa docs URL (e.g., `https://exa.ai/docs/search/quickstart.md`).

## Verification

1. Confirm `EXA_API_KEY` is configured via environment variables (no hardcoded keys).
2. Run a minimal `search` call with `contents={"highlights": True}` and check that `results` includes `title`, `url`, and `highlights`.

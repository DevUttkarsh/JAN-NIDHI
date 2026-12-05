---
name: firecrawl
description: >-
  Guides web scraping, crawling, site mapping, and LLM-powered structured data
  extraction using Firecrawl (firecrawl.dev) v2 SDKs, CLI, and MCP server. Use this
  skill when a project needs to convert dynamic websites or PDFs into clean Markdown,
  HTML, or schema-validated JSON, or configure Firecrawl MCP/CLI.
---

# Firecrawl (v2 API, SDKs, CLI & MCP)

Use Firecrawl (`firecrawl.dev`) to turn JavaScript-heavy web pages, sites, and PDFs into LLM-ready Markdown, HTML, or structured JSON.

## 1. Installation & Authentication

Set `FIRECRAWL_API_KEY` in `.env` (obtain from `firecrawl.dev`; a keyless rate-limited free tier is available for basic single-page scrapes).

- **TypeScript / Node.js**:
  ```bash
  npm install firecrawl
  ```
- **Python**:
  ```bash
  pip install firecrawl
  ```

## 2. Core v2 SDK Patterns

### TypeScript
```typescript
import { Firecrawl } from 'firecrawl';

const firecrawl = new Firecrawl({
  apiKey: process.env.FIRECRAWL_API_KEY,
});

// Single-page scrape
const doc = await firecrawl.scrape('https://firecrawl.dev', {
  formats: ['markdown', 'html'],
});

// Multi-page crawl
const crawlResponse = await firecrawl.crawl('https://firecrawl.dev', {
  limit: 100,
  scrapeOptions: { formats: ['markdown'] },
});
```

### Python
```python
from pydantic import BaseModel, Field
from typing import List
from firecrawl import Firecrawl

firecrawl = Firecrawl()  # reads FIRECRAWL_API_KEY from env

# Single-page scrape
scrape_result = firecrawl.scrape('https://firecrawl.dev', formats=['markdown', 'html'])

# Multi-page crawl
crawl_status = firecrawl.crawl(
    'https://firecrawl.dev',
    limit=100,
    scrape_options={'formats': ['markdown']},
)

# Structured extraction with Pydantic (or pass only urls + prompt for schema-less JSON)
class Item(BaseModel):
    title: str

class ResultSchema(BaseModel):
    items: List[Item] = Field(..., description="Extracted items")

extracted = firecrawl.extract(
    urls=['https://example.com'],
    prompt='Extract the items from the page.',
    schema=ResultSchema,
)
```

## 3. CLI (`firecrawl-cli`)

```bash
npx -y firecrawl-cli@latest init --all --browser
firecrawl scrape https://example.com
firecrawl map https://example.com
firecrawl setup mcp
```

## 4. MCP Server Configuration

- **OAuth (Recommended, keyless)**:
  ```json
  {
    "mcpServers": {
      "firecrawl": {
        "type": "http",
        "url": "https://mcp.firecrawl.dev/v2/mcp-oauth"
      }
    }
  }
  ```
- **API Key**: Point to `https://mcp.firecrawl.dev/v2/mcp` with a Bearer token.
- **Provided MCP tools**: `firecrawl_scrape`, `firecrawl_crawl`, `firecrawl_map`, and search tools.

## 5. Agent Documentation

- Onboarding skill reference: `https://www.firecrawl.dev/agent-onboarding/SKILL.md`
- Docs endpoints: `llms.txt` and `llms-full.txt` on `firecrawl.dev`.

## Verification

1. Confirm `FIRECRAWL_API_KEY` is loaded from `.env` (never hardcode secrets in source files).
2. Run a single-URL `scrape` smoke check (`formats: ['markdown']`) and verify non-empty Markdown output before enabling multi-page `crawl` jobs.

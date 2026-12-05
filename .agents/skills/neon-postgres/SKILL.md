---
name: neon-postgres
description: >-
  Guides setup, branching, serverless/ORM driver configuration, connection pooling,
  and MCP/CLI usage for Neon Serverless Postgres (neon.com). Use this skill when
  the user asks to provision a Neon database, manage database branches, configure
  @neondatabase/serverless, Drizzle ORM, or Prisma with Neon, or connect Neon MCP.
---

# Neon Serverless Postgres

Use Neon (`neon.com`) for serverless PostgreSQL with copy-on-write database branching, separated storage/compute, and built-in PgBouncer connection pooling.

## 1. CLI & Database Branching (`neonctl` / `neon`)

Install globally or run with `npx`:

```bash
npm install -g neonctl
neonctl auth
neonctl projects list
neonctl branches create
```

Link a local project and manage development branches:

```bash
neon link
neon checkout dev --create
```

Linking/branch checkout populates local `.env` / `.env.local` with branch-specific connection strings:
- `DATABASE_URL` — pooled connection string (PgBouncer) for runtime queries
- `DATABASE_URL_UNPOOLED` — direct unpooled connection string for migrations and DDL

## 2. Driver & ORM Selection

### `@neondatabase/serverless` (Serverless & Edge)
Choose the transport mode based on runtime workload:
- **HTTP Mode (`neon`)**: Stateless `fetch`-based queries. Fastest cold starts; ideal for single-shot queries in serverless/edge functions (Vercel Functions, Cloudflare Workers).
- **WebSocket Mode (`Pool` / `Client`)**: `node-postgres` (`pg`) compatible. Required for interactive sessions or multi-query transactions.

### Drizzle ORM
- Use `drizzle-orm/neon-http` with HTTP mode for stateless/edge endpoints.
- Use `drizzle-orm/neon-serverless` with WebSocket `Pool` when multi-query transactions or sessions are required.

### Prisma
Configure dual URLs because Neon's PgBouncer runs in **transaction mode**, which does not support prepared statements:
- `DATABASE_URL`: Pooled URL for high-concurrency runtime queries.
- `DIRECT_URL`: Unpooled URL for `prisma migrate dev`, seeding, and admin/DDL scripts.
- For edge runtimes without Node.js modules, pair with `@prisma/adapter-neon`.

## 3. Neon MCP Server (Development & Testing)

Install or register Neon's MCP server:

```bash
npx neon@latest mcp
```

For headless/CI environments:

```bash
neon mcp -y --agent <agent> --api-key <key>
```

- **Auth**: Prefer browser OAuth for local IDEs (avoids static secrets); use an API key for headless agents.
- **Safety**: Intended primarily for development and testing environments. Always review schema migrations and write SQL before execution.

## 4. Official Skills & Docs Index

- Machine-readable docs index: `https://neon.com/docs/llms.txt`
- Official Neon agent skills package: `npx skills add neondatabase/agent-skills -s neon-postgres`

## Verification

1. Confirm `.env` / `.env.local` defines both pooled (`DATABASE_URL`) and unpooled (`DATABASE_URL_UNPOOLED` / `DIRECT_URL`) strings when using migrations.
2. Run a schema push/migration against the unpooled URL and verify a test query succeeds via the pooled runtime driver.

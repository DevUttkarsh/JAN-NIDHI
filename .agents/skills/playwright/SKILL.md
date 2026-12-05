---
name: playwright
description: >-
  Guides end-to-end browser testing, resilient locator design, web-first assertions,
  Codegen recording, Playwright CLI, and Playwright MCP/agent workflows (playwright.dev).
  Use this skill when adding E2E tests, debugging flaky UI assertions, or automating
  browsers with Playwright.
---

# Playwright E2E Testing, CLI & MCP (`playwright.dev`)

Use Playwright (`playwright.dev`) for cross-browser end-to-end testing (Chromium, Firefox, WebKit), Codegen recording, CLI automation, and accessibility-tree-driven MCP workflows.

## 1. Essential Commands

```bash
# Test Runner
npx playwright test                     # Run all tests
npx playwright test --ui                # Interactive UI mode
npx playwright test --debug             # Debug with Playwright Inspector
npx playwright test -g "test title"     # Run tests matching pattern

# Codegen (Record & Replay)
npx playwright codegen https://example.com
npx playwright codegen --device="iPhone 13" https://example.com

# CLI & Native AI / MCP Tools
npx playwright cli open https://example.com --headed
npx playwright mcp
npx playwright init-agents              # Initialize planner, generator, healer agents
```

## 2. Resilient Test Architecture

### Prioritize User-Facing Locators
Avoid brittle XPath or deep CSS selectors. Prefer semantic locators or explicit test IDs:
- `page.getByRole('button', { name: 'Submit' })`
- `page.getByLabel(...)`, `page.getByText(...)`, or `page.getByTestId(...)`

### Always Use Web-First Auto-Retrying Assertions
Never pair `page.waitForTimeout(...)` or one-shot checks (`isVisible()` + `toBeTruthy()`) with UI state changes:

```typescript
// Good: auto-waits and retries until visible or timed out
await expect(page.getByText('Welcome')).toBeVisible();

// Avoid: race-prone snapshot check
// const visible = await page.isVisible('#msg'); expect(visible).toBeTruthy();
```

### Accessibility-First UI & Safe AI Usage
- Playwright MCP operates on structured **accessibility trees** rather than pixel coordinates—keep semantic HTML and ARIA labels clean so both tests and browser agents remain reliable.
- Treat `codegen` and AI-generated tests as a first draft: refactor into clean Page Object / fixture patterns with explicit cleanup before merging.
- Run automated generators and agents strictly against local/staging/test environments, never production.

## Verification

1. Run `npx playwright test` (or targeted `-g` / file path) after every test edit and confirm all cases pass without `waitForTimeout` hacks.
2. Inspect trace/UI output (`--ui` or `--debug`) if any assertion flakes due to timing or selector ambiguity.

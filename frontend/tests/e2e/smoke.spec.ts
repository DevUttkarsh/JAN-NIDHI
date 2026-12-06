import { expect, test } from "@playwright/test";

test.describe("JAN NIDHI Full-Stack E2E", () => {
  test("public portal renders live backend data, dark mode, map heatmap, evidence, and AI assistant", async ({
    page,
  }) => {
    await page.goto("/");
    await expect(page.getByRole("heading", { level: 1, name: "JAN NIDHI" })).toBeVisible();
    await expect(page.getByText("Every Rupee Accounted For. Every Project Visible.").first()).toBeVisible();
    await expect(page.getByText("34 / 36 States & UTs")).toBeVisible({ timeout: 10000 });

    // Dark mode toggle
    await page.getByRole("button", { name: "Toggle Dark Mode" }).click();
    await expect(page.locator("html")).toHaveClass(/dark/);

    await page.getByRole("link", { name: /Explore 28 States/i }).click();
    await expect(page).toHaveURL(/\/states/);
    await expect(page.getByRole("heading", { name: "States & Union Territories Directory" })).toBeVisible();

    await page.goto("/states/lakshadweep");
    await expect(page.getByText("Status: Not integrated")).toBeVisible({ timeout: 10000 });

    // Project detail + inline evidence & raw source snapshot
    await page.goto("/projects");
    await page.getByPlaceholder("Search project name or code...").fill("JN-OD-2025-001");
    await expect(page.getByText("JN-OD-2025-001")).toBeVisible({ timeout: 10000 });
    await page.getByText("JN-OD-2025-001").click();
    await expect(page.getByText("Official Physical Progress")).toBeVisible();
    await expect(page.getByText("Official Evidence & Supporting Documents")).toBeVisible();
    await expect(page.getByText("Raw Source Record Snapshot:")).toBeVisible();

    // Map heatmap + category filter + area selection
    await page.goto("/map");
    await expect(page.getByRole("button", { name: /Heatmap: ON/i })).toBeVisible();
    await expect(page.getByRole("button", { name: /Select Area on Map/i })).toBeVisible();

    await page.goto("/analytics");
    await expect(page.getByText("8. District-wise Project Distribution")).toBeVisible({ timeout: 10000 });

    await page.goto("/assistant");
    await expect(
      page.getByRole("heading", { name: "JAN NIDHI AI – Government Transparency Assistant" }),
    ).toBeVisible();
    await page.getByRole("button", { name: "How much funding was released for projects in Odisha?" }).click();
    await expect(page.getByText(/Verified JAN NIDHI summary for/i)).toBeVisible({ timeout: 10000 });
  });

  test("citizen OTP login shows 60s resend cooldown and logs in", async ({ page }) => {
    await page.goto("/login");
    await page.getByPlaceholder("you@example.com").fill("e2e_citizen@example.com");
    await page.getByRole("button", { name: "Send OTP" }).click();

    await expect(page.getByRole("button", { name: /Resend \(\d+s\)/ })).toBeVisible({ timeout: 10000 });
    await expect(page.getByText("Development OTP Preview:")).toBeVisible();

    const codeText = await page.locator("span.font-mono.font-bold").textContent();
    expect(codeText?.trim()).toMatch(/^\d{6}$/);

    await page.getByPlaceholder("123456").fill(codeText!.trim());
    await page.getByRole("button", { name: "Verify OTP & Sign In" }).click();
    await expect(page).toHaveURL(/\/$/);
    await expect(page.getByText("e2e_citizen")).toBeVisible({ timeout: 10000 });
  });

  test("admin login authenticates and opens 19-module admin portal", async ({ page }) => {
    await page.goto("/admin/login");
    await page.locator('input[type="email"]').fill("admin@jannidhi.org");
    await page.locator('input[type="password"]').fill("ChangeMe!JanNidhi2026");
    await page.getByRole("button", { name: "Sign In to Admin Portal" }).click();

    await expect(page).toHaveURL(/\/admin$/);
    await expect(page.getByRole("heading", { name: "1. Admin Dashboard" })).toBeVisible({ timeout: 10000 });
    await expect(page.getByText("Integrated Sources")).toBeVisible();
  });
});

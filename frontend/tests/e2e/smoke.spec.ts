import { expect, test } from "@playwright/test";

test.describe("JAN NIDHI Full-Stack E2E", () => {
  test("public portal renders live backend data across home, states, projects, analytics, and assistant", async ({
    page,
  }) => {
    await page.goto("/");
    await expect(page.getByRole("heading", { level: 1, name: "JAN NIDHI" })).toBeVisible();
    await expect(page.getByText("Every Rupee Accounted For. Every Project Visible.").first()).toBeVisible();
    await expect(page.getByText("5 / 36 States & UTs")).toBeVisible({ timeout: 10000 });

    await page.getByRole("link", { name: /Explore 28 States/i }).click();
    await expect(page).toHaveURL(/\/states/);
    await expect(page.getByRole("heading", { name: "States & Union Territories Directory" })).toBeVisible();

    await page.goto("/states/tamil-nadu");
    await expect(page.getByText("Status: Not integrated")).toBeVisible({ timeout: 10000 });

    await page.goto("/projects");
    await expect(page.getByText("JN-OD-2025-001")).toBeVisible({ timeout: 10000 });
    await page.getByText("JN-OD-2025-001").click();
    await expect(page.getByText("Official Physical Progress")).toBeVisible();

    await page.goto("/analytics");
    await expect(page.getByText("8. District-wise Project Distribution")).toBeVisible({ timeout: 10000 });

    await page.goto("/assistant");
    await expect(
      page.getByRole("heading", { name: "JAN NIDHI AI – Government Transparency Assistant" }),
    ).toBeVisible();
    await page.getByRole("button", { name: "How much funding was released for projects in Odisha?" }).click();
    await expect(page.getByText(/Verified JAN NIDHI summary for/i)).toBeVisible({ timeout: 10000 });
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

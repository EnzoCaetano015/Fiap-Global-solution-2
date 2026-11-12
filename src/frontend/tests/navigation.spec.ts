import { expect, test } from "@playwright/test";

test("official catalog: search, details, pagination and real indicators", async ({
  page,
}) => {
  const errors: string[] = [];
  page.on("pageerror", (error) => errors.push(error.message));
  await page.goto("/");
  await expect(
    page.getByText("92 unidades nas listas consultadas"),
  ).toBeVisible();
  await page.getByRole("link", { name: "Conhecer o catálogo" }).click();
  await expect(page.getByRole("heading", { level: 1 })).toBeFocused();
  await expect(page.getByRole("status")).toContainText(
    "92 unidade(s) encontrada(s)",
  );
  await expect(page.getByLabel("Distrito", { exact: true })).toBeDisabled();
  await page.getByLabel("Tipo de unidade").selectOption("CRAS");
  await page.getByLabel("Nome ou endereço da unidade").fill("cras sao mateus");
  await page.getByRole("button", { name: "Consultar catálogo" }).click();
  await expect(page.getByRole("status")).toContainText(
    "1 unidade(s) encontrada(s)",
  );
  await page.getByRole("link", { name: /^CRAS SÃO MATEUS$/i }).click();
  await expect(
    page.getByRole("heading", { name: /^CRAS SÃO MATEUS$/i }),
  ).toBeVisible();
  await expect(
    page.getByRole("link", { name: "Consultar fonte oficial" }),
  ).toHaveAttribute("href", /www2\.prefeitura\.sp\.gov\.br/);
  await expect(
    page.getByText("Conferência documental", { exact: true }),
  ).toBeVisible();
  await expect(page.getByText("11/11/2026", { exact: true })).toBeVisible();
  await page.getByRole("link", { name: "Voltar para a busca" }).click();
  await expect(page.getByRole("status")).toContainText("92 unidade(s)");
  await page.getByRole("button", { name: "Próxima página" }).click();
  await expect(
    page.getByRole("navigation", { name: "Paginação" }),
  ).toContainText("Página 2 de 5");
  await page
    .getByLabel("Nome ou endereço da unidade")
    .fill("nome-inexistente-xyz");
  await page.getByRole("button", { name: "Consultar catálogo" }).click();
  await expect(
    page.getByRole("heading", { name: "Nenhuma unidade encontrada" }),
  ).toBeVisible();
  await page.getByRole("button", { name: "Limpar filtros" }).click();
  await expect(page.getByRole("status")).toContainText("92 unidade(s)");
  await expect(page.getByLabel("Nome ou endereço da unidade")).toHaveValue("");
  await page.getByRole("link", { name: "Indicadores", exact: true }).click();
  await expect(
    page.getByRole("heading", { name: "Sem distrito informado" }),
  ).toBeVisible();
  const table = page.getByRole("table", { name: "Por tipo", exact: true });
  await expect(
    table.getByRole("row", { name: "CRAS 54", exact: true }),
  ).toBeVisible();
  await expect(
    table.getByRole("row", { name: "CREAS 32", exact: true }),
  ).toBeVisible();
  await expect(
    table.getByRole("row", { name: "Centro POP 6", exact: true }),
  ).toBeVisible();
  await expect(page.getByRole("figure")).toHaveAccessibleName(/CRAS: 54/);
  await expect(page.getByText("Não disponível", { exact: true })).toHaveCount(
    0,
  );
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= window.innerWidth,
    ),
  ).toBe(true);
  expect(errors).toEqual([]);
});

test("shows connection failure and retries", async ({ page }) => {
  await page.route("**/api/v1/units*", (route) => route.abort());
  await page.goto("/buscar");
  await expect(page.getByRole("alert")).toContainText(
    "Não foi possível carregar as informações",
  );
  await page.unroute("**/api/v1/units*");
  await page
    .getByRole("button", { name: "Tentar novamente", exact: true })
    .click();
  await expect(page.getByRole("status")).toContainText("92 unidade(s)");
});

test("announces pending requests", async ({ page }) => {
  let release!: () => void;
  const gate = new Promise<void>((resolve) => {
    release = resolve;
  });
  await page.route("**/api/v1/units*", async (route) => {
    await gate;
    await route.continue();
  });
  await page.goto("/buscar");
  try {
    await expect(page.getByRole("status")).toContainText(
      "Consultando o catálogo",
    );
    await expect(
      page.getByRole("button", { name: "Consultar catálogo" }),
    ).toBeDisabled();
  } finally {
    release();
  }
  await expect(page.getByRole("status")).toContainText("92 unidade(s)");
});

test("keyboard reaches the labeled search field", async ({ page }) => {
  await page.goto("/buscar");
  await page.keyboard.press("Tab");
  await expect(
    page.getByRole("link", { name: "Pular para o conteúdo" }),
  ).toBeFocused();
  await page.keyboard.press("Enter");
  await page.keyboard.press("Tab");
  await expect(page.getByLabel("Nome ou endereço da unidade")).toBeFocused();
});

test("represents an unloaded catalog without fake totals", async ({ page }) => {
  // An intercepted empty-state fixture; the primary flow uses the real imported API.
  await page.route("**/api/v1/units*", (route) =>
    route.fulfill({
      json: {
        status: "not_loaded",
        message: "Fixture: base não carregada",
        items: [],
        total: 0,
        page: 1,
        page_size: 20,
        total_pages: 0,
      },
    }),
  );
  await page.goto("/buscar");
  await expect(
    page.getByRole("heading", { name: "O catálogo está sendo preparado" }),
  ).toBeVisible();
  await expect(page.getByText("0 unidade(s) encontrada(s)")).toHaveCount(0);
});

test("metadata errors do not hide available results", async ({ page }) => {
  await page.route("**/api/v1/catalog/metadata", (route) => route.abort());
  await page.goto("/buscar");
  await expect(page.getByRole("status")).toContainText("92 unidade(s)");
  await expect(
    page.getByRole("heading", { name: "Fontes temporariamente indisponíveis" }),
  ).toBeVisible();
  await page.unroute("**/api/v1/catalog/metadata");
  await page.getByRole("button", { name: "Tentar carregar fontes" }).click();
  await expect(page.getByLabel("Tipo de unidade")).toBeEnabled();
});

test("missing units have a recoverable page", async ({ page }) => {
  await page.goto("/unidades/1");
  await expect(
    page.getByRole("heading", { name: "Unidade não encontrada" }),
  ).toBeVisible();
  await page.getByRole("link", { name: "Voltar para a busca" }).click();
  await expect(page.getByRole("status")).toContainText("92 unidade(s)");
});

import { expect, test } from "@playwright/test";

test("negated service is excluded while positive need is retained", async ({ page }) => {
  await page.goto("/orientacao");
  await page.getByLabel("Qual é sua necessidade?").fill("Não preciso do CRAS, mas sofro violência");
  await page.getByRole("button", { name: "Consultar orientação", exact: true }).click();
  await expect(page.getByRole("heading", { name: "CREAS — proteção social especial" })).toBeVisible();
  await expect(page.getByRole("heading", { name: "CRAS — proteção social básica" })).toHaveCount(0);
  await page.getByRole("link", { name: "Consultar unidades deste tipo" }).click();
  await expect(page).toHaveURL(/\/buscar\?type=CREAS$/);
  await expect(page.getByRole("status")).toContainText("32 unidade(s)");
});

test("different needs support all three types independently", async ({ page }) => {
  await page.goto("/orientacao");
  await page.getByLabel("Qual é sua necessidade?").fill("Preciso de CRAS, CREAS e Centro POP");
  await page.getByRole("button", { name: "Consultar orientação", exact: true }).click();
  await expect(page.getByRole("link", { name: "Consultar unidades deste tipo" })).toHaveCount(3);
  await expect(page.getByRole("heading", { name: "CRAS — proteção social básica" })).toBeVisible();
  await expect(page.getByRole("heading", { name: "CREAS — proteção social especial" })).toBeVisible();
  await expect(page.getByRole("heading", { name: "Centro POP — referência para pessoas em situação de rua" })).toBeVisible();
});

test("orientation to filtered catalog and details; no need in URLs or browser storage", async ({
  page,
}) => {
  const errors: string[] = [];
  page.on("pageerror", (error) => errors.push(error.message));
  await page.goto("/");
  await page.getByRole("link", { name: "Receber orientação" }).click();
  await page
    .getByRole("button", { name: "Cadastro Único", exact: true })
    .click();
  const text = await page.getByLabel("Qual é sua necessidade?").inputValue();
  const sent = page.waitForRequest(
    (request) =>
      request.method() === "POST" &&
      request.url().endsWith("/api/v1/recommendations"),
  );
  await page
    .getByRole("button", { name: "Consultar orientação", exact: true })
    .click();
  const request = await sent;
  expect(request.postDataJSON()).toEqual({ need: text });
  expect(request.url()).not.toContain(text);
  await expect(
    page.getByRole("heading", { name: "CRAS — proteção social básica" }),
  ).toBeVisible();
  await expect(page.getByText(/54 registro\(s\) deste tipo/)).toBeVisible();
  await expect(
    page.getByRole("link", { name: "Fonte oficial 1", exact: true }),
  ).toHaveAttribute("href", /prefeitura\.sp\.gov\.br/);
  await page
    .getByRole("link", { name: "Consultar unidades deste tipo" })
    .click();
  await expect(page).toHaveURL(/\/buscar\?type=CRAS$/);
  await expect(page.getByLabel("Tipo de unidade")).toHaveValue("CRAS");
  await expect(page.getByRole("status")).toContainText("54 unidade(s)");
  await page.getByRole("article").getByRole("link").first().click();
  await expect(
    page.getByRole("link", { name: "Consultar fonte oficial" }),
  ).toBeVisible();
  expect(
    await page.evaluate(() => ({
      local: { ...localStorage },
      session: { ...sessionStorage },
    })),
  ).toEqual({ local: {}, session: {} });
  expect(page.url()).not.toContain("need=");
  expect(errors).toEqual([]);
});

test("editing clears old results and unknown text abstains", async ({
  page,
}) => {
  await page.goto("/orientacao");
  await page.getByLabel("Qual é sua necessidade?").fill("Estou sem teto");
  await page
    .getByRole("button", { name: "Consultar orientação", exact: true })
    .click();
  await expect(
    page.getByRole("heading", {
      name: "Centro POP — referência para pessoas em situação de rua",
    }),
  ).toBeVisible();
  await page
    .getByLabel("Qual é sua necessidade?")
    .fill("Preciso consertar um computador");
  await expect(
    page.getByRole("link", { name: "Consultar unidades deste tipo" }),
  ).toHaveCount(0);
  await page
    .getByRole("button", { name: "Consultar orientação", exact: true })
    .click();
  await expect(
    page.getByRole("heading", {
      name: "Não encontramos correspondência suficiente",
    }),
  ).toBeVisible();
  await page.getByRole("button", { name: "Limpar consulta" }).click();
  await expect(page.getByLabel("Qual é sua necessidade?")).toHaveValue("");
});

test("two types are presented as possibilities without confidence percentages", async ({
  page,
}) => {
  await page.goto("/orientacao");
  await page
    .getByLabel("Qual é sua necessidade?")
    .fill("Quero orientação no CRAS e no CREAS");
  await page
    .getByRole("button", { name: "Consultar orientação", exact: true })
    .click();
  await expect(
    page.getByRole("heading", { name: "Mais de uma possibilidade" }),
  ).toBeVisible();
  await expect(
    page.getByRole("link", { name: "Consultar unidades deste tipo" }),
  ).toHaveCount(2);
  await expect(page.getByLabel("Resultado da orientação")).not.toContainText(
    "%",
  );
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  ).toBe(true);
});

test("pending prevents concurrent submissions", async ({ page }) => {
  let release!: () => void;
  const gate = new Promise<void>((resolve) => {
    release = resolve;
  });
  let requests = 0;
  await page.route("**/api/v1/recommendations", async (route) => {
    requests++;
    await gate;
    await route.continue();
  });
  await page.goto("/orientacao");
  await page.getByLabel("Qual é sua necessidade?").fill("cadunico");
  await page
    .getByRole("button", { name: "Consultar orientação", exact: true })
    .click();
  try {
    await expect(page.getByRole("status")).toContainText(
      "Comparando com os perfis",
    );
    await expect(page.getByLabel("Qual é sua necessidade?")).toBeDisabled();
    await expect(
      page.getByRole("button", { name: "Consultar orientação", exact: true }),
    ).toBeDisabled();
    await page
      .locator("form")
      .evaluate((form) =>
        form.dispatchEvent(
          new Event("submit", { bubbles: true, cancelable: true }),
        ),
      );
    expect(requests).toBe(1);
  } finally {
    release();
  }
  await expect(
    page.getByRole("heading", { name: "CRAS — proteção social básica" }),
  ).toBeVisible();
});

test("transport failure has a working retry", async ({ page }) => {
  await page.route("**/api/v1/recommendations", (route) => route.abort());
  await page.goto("/orientacao");
  await page.getByLabel("Qual é sua necessidade?").fill("cadunico");
  await page
    .getByRole("button", { name: "Consultar orientação", exact: true })
    .click();
  await expect(page.getByRole("alert")).toContainText(
    "Orientação indisponível",
  );
  await page.unroute("**/api/v1/recommendations");
  await page
    .getByRole("button", { name: "Revisar e tentar novamente" })
    .click();
  await expect(
    page.getByRole("heading", { name: "CRAS — proteção social básica" }),
  ).toBeVisible();
});

for (const reason of ["catalog_not_loaded", "profiles_unavailable"]) {
  test(`explicit unavailable state: ${reason}`, async ({ page }) => {
    await page.route("**/api/v1/recommendations", (route) =>
      route.fulfill({
        status: 503,
        json: {
          status: "unavailable",
          reason,
          message: "Fixture de indisponibilidade",
        },
      }),
    );
    await page.goto("/orientacao");
    await page.getByLabel("Qual é sua necessidade?").fill("cadunico");
    await page
      .getByRole("button", { name: "Consultar orientação", exact: true })
      .click();
    await expect(page.getByRole("alert")).toContainText(
      "temporariamente indisponível",
    );
    await expect(
      page.getByRole("link", { name: "Consultar o catálogo completo" }),
    ).toBeVisible();
  });
}

test("district with no units is respected", async ({ page }) => {
  // A synthetic metadata option exercises a state absent from the current real snapshot.
  await page.route("**/api/v1/catalog/metadata", async (route) => {
    const response = await route.fetch();
    const body = await response.json();
    await route.fulfill({ response, json: { ...body, districts: ["Sé"] } });
  });
  await page.goto("/orientacao");
  await page.getByLabel("Distrito (opcional)").selectOption("Sé");
  await page.getByLabel("Qual é sua necessidade?").fill("cadunico");
  await page
    .getByRole("button", { name: "Consultar orientação", exact: true })
    .click();
  await expect(
    page.getByRole("heading", { name: "Sem unidades para este filtro" }),
  ).toBeVisible();
  await expect(
    page.getByRole("link", { name: "Consultar unidades deste tipo" }),
  ).toHaveCount(0);
});

test("catalog validates filters supplied by a link", async ({ page }) => {
  await page.goto("/buscar?type=HOSPITAL&district=%20");
  await expect(
    page.getByText(
      "Alguns parâmetros do link eram inválidos e foram desconsiderados.",
    ),
  ).toBeVisible();
  await expect(page.getByRole("status")).toContainText("92 unidade(s)");
  await page.goto("/buscar?type=CRAS&district=Se");
  await expect(page.getByText(/Filtro de distrito aplicado:/)).toContainText(
    "Se",
  );
  await expect(
    page.getByRole("heading", { name: "Nenhuma unidade encontrada" }),
  ).toBeVisible();
});

test("leaving the page discards consultation text and result", async ({
  page,
}) => {
  await page.goto("/orientacao");
  await page.getByLabel("Qual é sua necessidade?").fill("cadunico");
  await page
    .getByRole("button", { name: "Consultar orientação", exact: true })
    .click();
  await expect(
    page.getByRole("heading", { name: "CRAS — proteção social básica" }),
  ).toBeVisible();
  await page
    .getByRole("link", { name: "Buscar unidades", exact: true })
    .click();
  await page.getByRole("link", { name: "Orientação", exact: true }).click();
  await expect(page.getByLabel("Qual é sua necessidade?")).toHaveValue("");
  await expect(
    page.getByRole("link", { name: "Consultar unidades deste tipo" }),
  ).toHaveCount(0);
});

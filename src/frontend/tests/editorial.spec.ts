import { expect, test, type Page } from "@playwright/test";

async function speechMock(page: Page, mode = "local") {
  await page.addInitScript(
    ({ mode }) => {
      const target = new EventTarget();
      const local = {
        name: "Português Brasil",
        lang: "pt-BR",
        localService: true,
      };
      const remote = { name: "Remota", lang: "pt-BR", localService: false };
      const english = { name: "English", lang: "en-US", localService: true };
      const state = {
        utterances: [] as { text: string; voice: unknown }[],
        cancelled: 0,
        last: null as any,
        voices:
          mode === "late"
            ? []
            : mode === "remote"
              ? [remote, english]
              : mode === "none"
                ? []
                : [remote, { ...local, lang: "pt-PT" }, local],
      };
      Object.defineProperty(window, "__speechTest", { value: state });
      Object.defineProperty(window, "SpeechSynthesisUtterance", {
        value: class {
          text: string;
          constructor(text: string) {
            this.text = text;
          }
        },
      });
      Object.defineProperty(window, "speechSynthesis", {
        value: {
          getVoices: () => state.voices,
          addEventListener: target.addEventListener.bind(target),
          removeEventListener: target.removeEventListener.bind(target),
          speak: (u: any) => {
            state.utterances.push({ text: u.text, voice: u.voice });
            state.last = u;
            if (mode === "error") u.onerror?.({ error: "synthesis-failed" });
          },
          cancel: () => {
            state.cancelled++;
          },
        },
      });
      Object.defineProperty(window, "__provideVoice", {
        value: () => {
          state.voices = [local];
          target.dispatchEvent(new Event("voiceschanged"));
        },
      });
    },
    { mode },
  );
}

async function orient(
  page: Page,
  need = "Preciso atualizar meu Cadastro Único. synthetic-private-marker",
) {
  await page.goto("/orientacao");
  await page.getByLabel("Qual é sua necessidade?").fill(need);
  await page
    .getByRole("button", { name: "Consultar orientação", exact: true })
    .click();
  await expect(
    page.getByRole("button", { name: "Ouvir orientação", exact: true }).first(),
  ).toBeVisible();
}

test("unsupported speech API leaves the text usable without browser errors", async ({
  page,
}) => {
  const errors: string[] = [];
  page.on("pageerror", (e) => errors.push(e.message));
  await page.addInitScript(() =>
    Object.defineProperty(window, "speechSynthesis", { value: undefined }),
  );
  await orient(page);
  await expect(
    page.getByRole("button", { name: "Ouvir orientação", exact: true }),
  ).toBeDisabled();
  await expect(
    page.getByRole("heading", { name: "CRAS — proteção social básica" }),
  ).toBeVisible();
  expect(errors).toEqual([]);
});

test("speech uses local Portuguese, never sends the query, and stops on edit", async ({
  page,
}) => {
  await speechMock(page);
  await orient(page);
  await expect(
    page.getByRole("button", { name: "Ouvir orientação", exact: true }),
  ).toBeEnabled();
  await page
    .getByRole("button", { name: "Ouvir orientação", exact: true })
    .click();
  await expect(
    page.getByRole("button", { name: "Parar leitura" }),
  ).toBeVisible();
  const spoken = await page.evaluate(
    () => (window as any).__speechTest.utterances,
  );
  expect(spoken).toHaveLength(1);
  expect(spoken[0].voice).toMatchObject({ localService: true, lang: "pt-BR" });
  expect(spoken[0].text).not.toContain("synthetic-private-marker");
  expect(spoken[0].text).toContain("CRAS");
  await page.getByLabel("Qual é sua necessidade?").fill("Outra consulta");
  expect(
    await page.evaluate(() => (window as any).__speechTest.cancelled),
  ).toBe(1);
  await expect(page.getByRole("button", { name: "Parar leitura" })).toHaveCount(
    0,
  );
});

for (const mode of ["remote", "none"]) {
  test(`speech rejects unavailable/local non-Portuguese voices: ${mode}`, async ({
    page,
  }) => {
    await speechMock(page, mode);
    await orient(page);
    await expect(
      page.getByRole("button", { name: "Ouvir orientação", exact: true }),
    ).toBeDisabled();
    await expect(
      page.getByText("Voz local em português indisponível neste navegador."),
    ).toBeVisible();
    expect(
      await page.evaluate(() => (window as any).__speechTest.utterances),
    ).toEqual([]);
  });
}

test("late voices are detected and explicit stop cancels playback", async ({
  page,
}) => {
  await speechMock(page, "late");
  await orient(page);
  await expect(
    page.getByRole("button", { name: "Ouvir orientação", exact: true }),
  ).toBeDisabled();
  await page.evaluate(() => (window as any).__provideVoice());
  await expect(
    page.getByRole("button", { name: "Ouvir orientação", exact: true }),
  ).toBeEnabled();
  await page
    .getByRole("button", { name: "Ouvir orientação", exact: true })
    .click();
  await page.getByRole("button", { name: "Parar leitura" }).click();
  await expect(
    page.getByRole("button", { name: "Ouvir orientação", exact: true }),
  ).toBeVisible();
  expect(
    await page.evaluate(() => (window as any).__speechTest.cancelled),
  ).toBe(1);
});

test("only one control speaks and navigation cancels the utterance", async ({
  page,
}) => {
  await speechMock(page);
  await orient(page, "CRAS e CREAS");
  const buttons = page.getByRole("button", {
    name: "Ouvir orientação",
    exact: true,
  });
  await buttons.first().click();
  await page
    .getByRole("button", { name: "Ouvir orientação", exact: true })
    .click();
  await expect(page.getByRole("button", { name: "Parar leitura" })).toHaveCount(
    1,
  );
  expect(
    await page.evaluate(() => (window as any).__speechTest.cancelled),
  ).toBe(1);
  await page.getByRole("link", { name: "Início", exact: true }).click();
  expect(
    await page.evaluate(() => (window as any).__speechTest.cancelled),
  ).toBe(2);
});

test("speech failure preserves text and permits retry", async ({ page }) => {
  await speechMock(page, "error");
  await orient(page);
  await page
    .getByRole("button", { name: "Ouvir orientação", exact: true })
    .click();
  await expect(
    page.getByText(
      "Não foi possível reproduzir a leitura. Tente novamente ou consulte o texto.",
    ),
  ).toBeVisible();
  await expect(
    page.getByRole("button", { name: "Ouvir orientação", exact: true }),
  ).toBeEnabled();
  await expect(
    page.getByRole("heading", { name: "CRAS — proteção social básica" }),
  ).toBeVisible();
});

test("unit reading includes public institutional data", async ({ page }) => {
  await speechMock(page);
  await page.goto("/buscar");
  await page.getByRole("article").getByRole("link").first().click();
  await page.getByRole("button", { name: "Ouvir dados da unidade" }).click();
  const spoken = await page.evaluate(
    () => (window as any).__speechTest.utterances[0].text,
  );
  expect(spoken).toContain("Endereço:");
  expect(spoken).toContain("Telefone:");
  await page.getByRole("button", { name: "Parar leitura" }).click();
});

test("quality metrics show actual missing fields and grouped source tables", async ({
  page,
}) => {
  await page.goto("/indicadores");
  await expect(
    page.getByRole("heading", { name: "Qualidade dos dados", exact: true }),
  ).toBeVisible();
  const summary = page.getByRole("region", {
    name: "Tabela de qualidade: Catálogo completo",
  });
  await expect(
    summary.getByRole("row", { name: "Distrito 0 92 0%" }),
  ).toBeVisible();
  await expect(
    summary.getByRole("row", { name: "Telefone 92 0 100%" }),
  ).toBeVisible();
  await page
    .locator(".quality-group")
    .filter({ hasText: "CRAS · 54 registros" })
    .locator("summary")
    .click();
  await expect(
    page.getByRole("region", {
      name: "Tabela de qualidade: CRAS",
      exact: true,
    }),
  ).toBeVisible();
  expect(await page.locator(".quality-group").count()).toBe(17);
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  ).toBe(true);
});

test("quality failure is independent of indicators and retries", async ({
  page,
}) => {
  await page.route("**/api/v1/catalog/quality", (r) => r.abort());
  await page.goto("/indicadores");
  await expect(
    page.getByRole("heading", { name: "Total de unidades" }),
  ).toBeVisible();
  await expect(page.getByRole("alert")).toBeVisible();
  await page.unroute("**/api/v1/catalog/quality");
  await page
    .getByRole("button", { name: "Tentar novamente", exact: true })
    .click();
  await expect(
    page.getByRole("region", {
      name: "Tabela de qualidade: Catálogo completo",
    }),
  ).toBeVisible();
});

test("five editorial pages keep local fonts, layout and reduced-motion support", async ({
  page,
}, testInfo) => {
  const errors: string[] = [];
  const requests: string[] = [];
  page.on("pageerror", (e) => errors.push(e.message));
  page.on("request", (r) => requests.push(r.url()));
  await page.emulateMedia({ reducedMotion: "reduce" });
  for (const [name, path] of [
    ["home", "/"],
    ["search", "/buscar"],
    ["orientation", "/orientacao"],
    ["indicators", "/indicadores"],
  ]) {
    await page.goto(path);
    await page.locator("h1").waitFor();
    await page.evaluate(() => document.fonts.ready);
    if (name === "indicators")
      await page
        .getByRole("region", { name: "Tabela de qualidade: Catálogo completo" })
        .waitFor();
    expect(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    ).toBe(true);
    await page.screenshot({
      path: testInfo.outputPath(`${name}.png`),
      fullPage: true,
    });
  }
  await page.goto("/buscar");
  await page.getByRole("article").getByRole("link").first().click();
  await expect(
    page.getByRole("button", { name: "Ouvir dados da unidade" }),
  ).toBeVisible();
  await page.screenshot({
    path: testInfo.outputPath("detail.png"),
    fullPage: true,
  });
  expect(
    await page.evaluate(
      () => getComputedStyle(document.querySelector("h1")!).fontFamily,
    ),
  ).toContain("Newsreader");
  expect(
    await page.evaluate(() => getComputedStyle(document.body).fontFamily),
  ).toContain("Manrope");
  expect(
    requests.some((url) => /fonts\.(googleapis|gstatic)\.com/.test(url)),
  ).toBe(false);
  expect(
    await page.evaluate(
      () => getComputedStyle(document.querySelector("a")!).transitionDuration,
    ),
  ).toBe("0s");
  expect(errors).toEqual([]);
});

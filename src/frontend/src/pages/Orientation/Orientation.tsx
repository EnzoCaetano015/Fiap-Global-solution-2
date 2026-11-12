import { Link } from "react-router-dom";
import { PageTitle } from "../../components/ui/PageTitle";
import { Button } from "../../components/ui/Button";
import { Notice } from "../../components/ui/Notice";
import { ServiceRecommendationCard } from "../../components/ServiceRecommendation/ServiceRecommendation";
import { useOrientationPage } from "./Orientation.hook";

export function Orientation() {
  const {
    need,
    district,
    submittedDistrict,
    validation,
    changeNeed,
    changeDistrict,
    chooseExample,
    submit,
    retry,
    clear,
    pending,
    result,
    error,
    errorMessage,
    examples,
    options,
    metadata,
  } = useOrientationPage();
  return (
    <>
      <PageTitle
        eyebrow="Encontre um ponto de partida"
        title="Onde buscar orientação?"
      >
        Descreva brevemente o que você procura. A ferramenta compara seu texto
        com os perfis de CRAS, CREAS e Centro POP.
      </PageTitle>
      <form
        onSubmit={submit}
        className="rounded-lg border border-line bg-panel p-5 md:p-7"
      >
        <label htmlFor="need">Qual é sua necessidade?</label>
        <textarea
          id="need"
          name="need"
          rows={4}
          required
          maxLength={500}
          value={need}
          onChange={changeNeed}
          disabled={pending}
          aria-invalid={!!validation}
          aria-describedby="need-help need-count need-error"
          placeholder="Ex.: preciso atualizar meu Cadastro Único"
          className="w-full rounded border border-muted bg-surface p-3"
        />
        <div className="mt-2 flex flex-wrap justify-between gap-3 text-xs text-muted">
          <p id="need-help" className="mb-0">
            Evite nomes, CPF, endereço pessoal ou detalhes sensíveis.
          </p>
          <span id="need-count">{need.length}/500</span>
        </div>
        <p
          id="need-error"
          className="mt-2 text-sm"
          role={validation ? "alert" : undefined}
        >
          {validation}
        </p>
        <p className="mb-2 text-xs font-semibold">
          Exemplos fictícios para experimentar
        </p>
        <div className="mb-5 flex flex-wrap gap-2">
          {examples.map((example) => (
            <Button
              type="button"
              variant="secondary"
              className="min-h-10 px-3 py-2 text-xs"
              key={example.id}
              data-example={example.id}
              onClick={chooseExample}
              disabled={pending}
            >
              {example.label}
            </Button>
          ))}
        </div>
        {options?.districts.length ? (
          <div className="mb-5">
            <label htmlFor="orientation-district">Distrito (opcional)</label>
            <select
              id="orientation-district"
              value={district}
              onChange={changeDistrict}
              disabled={pending}
            >
              <option value="">Sem filtro de distrito</option>
              {options.districts.map((value) => (
                <option key={value} value={value}>
                  {value}
                </option>
              ))}
            </select>
          </div>
        ) : (
          <p className="text-xs">
            As fontes atuais não informam distritos separados. A orientação não
            usa proximidade ou localização pessoal.
          </p>
        )}
        {metadata.resource.state === "error" ? (
          <div className="mb-4 text-sm">
            <p>Não foi possível consultar as opções de distrito.</p>
            <Button type="button" variant="secondary" onClick={metadata.retry}>
              Tentar carregar opções
            </Button>
          </div>
        ) : null}
        <div className="flex flex-wrap gap-3">
          <Button type="submit" pending={pending}>
            Consultar orientação
          </Button>
          <Button
            type="button"
            variant="secondary"
            onClick={clear}
            disabled={pending}
          >
            Limpar consulta
          </Button>
        </div>
      </form>
      <section
        aria-label="Resultado da orientação"
        aria-busy={pending}
        className="mt-7"
      >
        {pending ? (
          <p role="status">Comparando com os perfis de serviço…</p>
        ) : error ? (
          <div role="alert" className="rounded-lg border border-line p-6">
            <h2>Orientação indisponível</h2>
            <p>{errorMessage}</p>
            <Button variant="secondary" onClick={retry}>
              Revisar e tentar novamente
            </Button>
          </div>
        ) : result ? (
          <>
            <div
              role="status"
              className="mb-6 rounded-lg border border-line p-5"
            >
              <h2>
                {result.outcome === "multiple_matches"
                  ? "Mais de uma possibilidade"
                  : result.outcome === "no_match"
                    ? "Não encontramos correspondência suficiente"
                    : result.outcome === "no_units"
                      ? "Sem unidades para este filtro"
                      : "Um tipo de serviço para conhecer"}
              </h2>
              <p className="mb-0">{result.message}</p>
            </div>
            <div className="grid gap-5 md:grid-cols-2">
              {result.items.map((item) => (
                <ServiceRecommendationCard
                  key={item.type}
                  item={item}
                  district={submittedDistrict}
                />
              ))}
            </div>
            {result.outcome === "no_match" ? (
              <p className="mt-5">
                Experimente descrever a necessidade de outra forma, sem dados
                pessoais.
              </p>
            ) : null}
          </>
        ) : (
          <p className="text-sm">
            Sua orientação aparecerá aqui após a consulta.
          </p>
        )}
        <Link className="mt-6 inline-block text-sm" to="/buscar">
          Consultar o catálogo completo
        </Link>
      </section>
      <Notice title="Orientação informativa, com limites">
        O resultado indica correspondência de palavras com descrições públicas.
        Pode não compreender contexto, negação ou ironia. Não confirma
        elegibilidade, prioridade, vagas ou atendimento e não escolhe a melhor
        unidade para você. Consulte as fontes e confirme com a rede oficial.
      </Notice>
      <p className="mt-4 text-xs">
        Seu texto é processado localmente pelo serviço e não é gravado em banco,
        histórico ou enviado a provedores externos.
      </p>
    </>
  );
}

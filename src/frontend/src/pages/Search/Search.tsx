import { PageTitle } from "../../components/ui/PageTitle";
import { Notice } from "../../components/ui/Notice";
import { Failure, Loading } from "../../components/ui/RequestState";
import { EmptyCatalog } from "../../components/CatalogState/CatalogState";
import { CatalogProvenance } from "../../components/CatalogProvenance/CatalogProvenance";
import { UnitCard } from "../../components/UnitCard/UnitCard";
import { Button } from "../../components/ui/Button";
import { typeLabel } from "../../lib/catalog";
import { useSearchPage } from "./Search.hook";

export function Search() {
  const {
    resource,
    retry,
    submit,
    pending,
    draft,
    change,
    clear,
    previous,
    next,
    options,
    metadata,
    invalidLink,
    appliedDistrict,
  } = useSearchPage();
  return (
    <>
      <PageTitle eyebrow="Encontre orientação" title="Buscar unidades">
        Encontre CRAS, CREAS e Centros POP pelo nome ou endereço.
      </PageTitle>
      {invalidLink ? (
        <p className="mb-5 text-sm">
          Alguns parâmetros do link eram inválidos e foram desconsiderados.
        </p>
      ) : null}
      {appliedDistrict ? (
        <p className="mb-5 text-sm">
          Filtro de distrito aplicado: <strong>{appliedDistrict}</strong>. Se
          não houver registros, o território não será ampliado.
        </p>
      ) : null}
      <form
        onSubmit={submit}
        className="mb-7 rounded-lg border border-line bg-panel p-5 md:p-6"
      >
        <div className="mb-5">
          <label htmlFor="q">Nome ou endereço da unidade</label>
          <input
            id="q"
            name="q"
            type="search"
            maxLength={200}
            value={draft.q}
            onChange={change}
            placeholder="Ex.: Sé, Tiradentes ou Mooca"
            autoComplete="off"
          />
        </div>
        <div className="grid gap-4 md:grid-cols-2">
          <div>
            <label htmlFor="type">Tipo de unidade</label>
            <select
              id="type"
              name="type"
              value={draft.type}
              onChange={change}
              disabled={!options?.types.length}
            >
              <option value="">Todos os tipos</option>
              {options?.types.map((type) => (
                <option key={type} value={type}>
                  {typeLabel(type)}
                </option>
              ))}
            </select>
          </div>
          <div>
            <label htmlFor="district">Distrito</label>
            <select
              id="district"
              name="district"
              value={draft.district}
              onChange={change}
              disabled={!options?.districts.length}
              aria-describedby="district-help"
            >
              <option value="">Todos os distritos informados</option>
              {options?.districts.map((district) => (
                <option key={district} value={district}>
                  {district}
                </option>
              ))}
            </select>
            <p id="district-help" className="mt-2 mb-0 text-xs">
              {options && !options.districts.length
                ? "As fontes não informam o distrito separadamente. Use a busca por nome ou endereço."
                : "As opções são os distritos registrados nas fontes consultadas."}
            </p>
          </div>
        </div>
        <div className="mt-5 flex flex-wrap gap-3">
          <Button type="submit" pending={pending}>
            Consultar catálogo
          </Button>
          <Button
            type="button"
            variant="secondary"
            onClick={clear}
            disabled={pending}
          >
            Limpar filtros
          </Button>
        </div>
      </form>
      <section aria-label="Resultados" aria-busy={pending}>
        {resource.state === "loading" ? (
          <Loading />
        ) : resource.state === "error" ? (
          <Failure retry={retry} />
        ) : resource.data.status === "not_loaded" ? (
          <EmptyCatalog />
        ) : resource.data.items.length ? (
          <>
            <p role="status" className="mb-5 text-sm">
              <strong className="text-ink">
                {resource.data.total} unidade(s) encontrada(s)
              </strong>{" "}
              · Página {resource.data.page} de {resource.data.total_pages}
            </p>
            <div className="mb-6 grid gap-5 md:grid-cols-2 lg:grid-cols-3">
              {resource.data.items.map((unit) => (
                <UnitCard key={unit.id} unit={unit} />
              ))}
            </div>
            <nav
              aria-label="Paginação"
              className="flex flex-wrap items-center justify-between gap-4"
            >
              <Button
                variant="secondary"
                onClick={previous}
                disabled={pending || resource.data.page <= 1}
              >
                Página anterior
              </Button>
              <span className="text-sm">
                Página {resource.data.page} de {resource.data.total_pages}
              </span>
              <Button
                variant="secondary"
                onClick={next}
                disabled={
                  pending || resource.data.page >= resource.data.total_pages
                }
              >
                Próxima página
              </Button>
            </nav>
          </>
        ) : (
          <div
            role="status"
            className="rounded-lg border border-dashed border-line p-10 text-center"
          >
            <h2>Nenhuma unidade encontrada</h2>
            <p>
              Tente outro nome ou endereço, ou limpe os filtros. A ausência de
              resultados não significa ausência de atendimento na cidade.
            </p>
          </div>
        )}
      </section>
      {metadata.resource.state === "error" ? (
        <div className="mt-6">
          <Notice title="Fontes temporariamente indisponíveis">
            Não foi possível carregar as informações de origem e as opções de
            filtros.
          </Notice>
          <Button variant="secondary" onClick={metadata.retry}>
            Tentar carregar fontes
          </Button>
        </div>
      ) : options ? (
        <CatalogProvenance metadata={options} />
      ) : null}
      <Notice title="Antes de procurar atendimento">
        O catálogo informa onde buscar orientação. Não confirma vagas,
        benefícios ou a unidade responsável pelo seu território. A orientação
        por necessidade está disponível na página Orientação.
      </Notice>
    </>
  );
}

import { QualityPanel } from "../../components/QualityPanel/QualityPanel";
import { PageTitle } from "../../components/ui/PageTitle";
import { Notice } from "../../components/ui/Notice";
import { Button } from "../../components/ui/Button";
import { StatCard } from "../../components/ui/StatCard";
import { Failure, Loading } from "../../components/ui/RequestState";
import { EmptyCatalog } from "../../components/CatalogState/CatalogState";
import { CatalogProvenance } from "../../components/CatalogProvenance/CatalogProvenance";
import { Distribution } from "../../components/Distribution/Distribution";
import { TypeChart } from "../../components/TypeChart/TypeChart";
import { useDashboardPage } from "./Dashboard.hook";

export function Dashboard() {
  const { resource, retry, metadata, quality } = useDashboardPage();
  return (
    <>
      <PageTitle
        eyebrow="Transparência dos dados"
        title="Indicadores do catálogo"
      >
        Conheça as unidades registradas e os limites das informações
        disponíveis.
      </PageTitle>
      {resource.state === "loading" ? (
        <Loading />
      ) : resource.state === "error" ? (
        <Failure retry={retry} />
      ) : resource.data.status === "not_loaded" ? (
        <>
          <StatCard
            label="Unidades no catálogo"
            value="Não disponível"
            detail="Aguardando importação e revisão da base oficial."
          />
          <EmptyCatalog />
        </>
      ) : (
        <>
          <div className="mb-7 grid gap-5 md:grid-cols-3">
            <StatCard
              label="Total de unidades"
              value={resource.data.total_units}
            />
            <StatCard
              label="Tipos de unidade"
              value={Object.keys(resource.data.by_type).length}
            />
            <StatCard
              label="Sem distrito informado"
              value={resource.data.missing_district_count}
              detail="Localização administrativa não deduzida do bairro ou do nome."
            />
          </div>
          <TypeChart values={resource.data.by_type} />
          <div className="grid gap-5 md:grid-cols-2">
            <Distribution title="Por tipo" values={resource.data.by_type} />
            {Object.keys(resource.data.by_district).length ? (
              <Distribution
                title="Por distrito informado"
                values={resource.data.by_district}
              />
            ) : (
              <section className="data-panel">
                <h2>Por distrito informado</h2>
                <p>
                  As fontes consultadas não apresentam distrito em um campo
                  separado. Não é possível construir essa distribuição sem
                  acrescentar outra fonte verificável.
                </p>
              </section>
            )}
          </div>
        </>
      )}
      {quality.resource.state === "loading" ? (
        <Loading />
      ) : quality.resource.state === "error" ? (
        <section className="quality-section">
          <h2>Qualidade dos dados</h2>
          <Failure retry={quality.retry} />
        </section>
      ) : (
        <QualityPanel quality={quality.resource.data} />
      )}
      {metadata.resource.state === "ready" ? (
        <CatalogProvenance metadata={metadata.resource.data} />
      ) : metadata.resource.state === "error" ? (
        <div className="mt-6">
          <p>Não foi possível carregar as informações de origem.</p>
          <Button variant="secondary" onClick={metadata.retry}>
            Tentar carregar fontes
          </Button>
        </div>
      ) : null}
      <Notice title="Catálogo e impacto são medidas diferentes">
        As contagens mostram os registros das listas consultadas, não vagas,
        atendimentos ou melhoria no acesso aos serviços. O impacto será avaliado
        em outra etapa.
      </Notice>
    </>
  );
}

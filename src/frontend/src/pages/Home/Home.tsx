import { Icon } from "../../components/ui/Icon";
import { Link } from "react-router-dom";
import { Notice } from "../../components/ui/Notice";
import { Loading, Failure } from "../../components/ui/RequestState";
import { EmptyCatalog } from "../../components/CatalogState/CatalogState";
import { CatalogProvenance } from "../../components/CatalogProvenance/CatalogProvenance";
import { useHomePage } from "./Home.hook";
export function Home() {
  const { resource, retry } = useHomePage();
  return (
    <>
      <section className="home-hero">
        <div className="hero-copy">
          <p className="eyebrow">São Paulo · Assistência social</p>
          <h1 tabIndex={-1}>
            Encontrar apoio
            <br />
            começa com
            <br />
            <em>informação.</em>
          </h1>
          <p className="max-w-[530px] text-[1.05rem] text-muted">
            Um caminho mais simples para conhecer a rede de assistência social
            da cidade e encontrar onde buscar orientação.
          </p>
          <div className="hero-actions">
            <Link className="button-primary" to="/orientacao">
              Receber orientação <span aria-hidden="true">↗</span>
            </Link>
            <Link className="button-primary button-secondary" to="/buscar">
              Conhecer o catálogo
            </Link>
          </div>
          <p className="text-xs leading-relaxed text-muted">
            Sem cadastro. Sem coleta de dados pessoais.
          </p>
        </div>
        <aside>
          <div className="service-index">
            <div className="service-index-heading">
              <p className="eyebrow mb-0">Perto de quem precisa</p>
              <h2>
                Informação clara.
                <br />
                Apoio no território.
              </h2>
              <p>Conheça os tipos de unidade e consulte as fontes oficiais.</p>
            </div>
            <Link className="service-index-link" to="/buscar?type=CRAS">
              <span className="index-number">01 /</span>
              <strong>CRAS</strong>
              <Icon name="arrow" size={18} />
            </Link>
            <Link className="service-index-link" to="/buscar?type=CREAS">
              <span className="index-number">02 /</span>
              <strong>CREAS</strong>
              <Icon name="arrow" size={18} />
            </Link>
            <Link className="service-index-link" to="/buscar?type=CENTRO_POP">
              <span className="index-number">03 /</span>
              <strong>Centro POP</strong>
              <Icon name="arrow" size={18} />
            </Link>
          </div>
          <div className="hero-caption">
            <span>São Paulo · Assistência social</span>
            <span>Protótipo acadêmico · v0.1</span>
          </div>
        </aside>
      </section>
      <section aria-labelledby="network-title">
        <div className="section-heading">
          <p className="eyebrow">Entenda a rede</p>
          <h2 id="network-title">Cada unidade tem um papel</h2>
        </div>
        <div className="mb-5 grid gap-5 md:grid-cols-3">
          <article className="network-card">
            <span className="network-number">01 /</span>
            <h3>CRAS</h3>
            <p>
              Referência para proteção social básica e orientação sobre
              serviços, programas e benefícios.
            </p>
          </article>
          <article className="network-card">
            <span className="network-number">02 /</span>
            <h3>CREAS</h3>
            <p>
              Atendimento especializado a pessoas e famílias em situações de
              violação de direitos.
            </p>
          </article>
          <article className="network-card">
            <span className="network-number">03 /</span>
            <h3>Centro POP</h3>
            <p>
              Atendimento especializado e apoio a pessoas em situação de rua.
            </p>
          </article>
        </div>
        <p className="text-xs leading-relaxed text-muted">
          Descrições resumidas.{" "}
          <a href="https://www2.prefeitura.sp.gov.br/web/assistencia_social/w/acesso_a_informacao/178375">
            Consulte a orientação oficial da Prefeitura.
          </a>
        </p>
      </section>
      <section aria-label="Catálogo disponível" className="my-8">
        {resource.state === "loading" ? (
          <Loading />
        ) : resource.state === "error" ? (
          <Failure retry={retry} />
        ) : resource.data.status === "not_loaded" ? (
          <EmptyCatalog />
        ) : (
          <>
            <div className="catalog-summary">
              <div>
                <strong>{resource.data.total_units}</strong>{" "}
                <span>unidades nas listas consultadas</span>
              </div>
              <p>
                Busque pelo nome ou endereço e confira os contatos publicados
                pela Prefeitura.
              </p>
            </div>
            <CatalogProvenance metadata={resource.data} />
          </>
        )}
      </section>
      <Notice title="Informação para orientar sua busca">
        Consulte a unidade para confirmar atendimento. Este protótipo não é um
        serviço oficial e oferece orientação informativa por correspondência de
        termos.
      </Notice>
    </>
  );
}

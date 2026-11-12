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
      <section className="grid gap-8 py-10 md:grid-cols-[1.25fr_1fr] md:gap-16 md:py-16">
        <div>
          <p className="mb-6 text-[0.71rem] font-bold uppercase tracking-[0.14em] text-muted">
            São Paulo · Assistência social
          </p>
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
          <div className="mb-4 flex flex-wrap gap-3">
            <Link className="button-primary" to="/orientacao">
              Receber orientação <span aria-hidden="true">↗</span>
            </Link>
            <Link
              className="button-primary bg-transparent text-forest hover:bg-panel"
              to="/buscar"
            >
              Conhecer o catálogo
            </Link>
          </div>
          <p className="text-xs leading-relaxed text-muted">
            Sem cadastro. Sem coleta de dados pessoais.
          </p>
        </div>
        <aside className="flex flex-col items-center justify-center rounded-t-[130px] rounded-b-xl border border-[#c9d9ca] bg-[#e7eee1] px-10 py-8 text-center">
          <span
            className="font-serif text-8xl leading-snug text-[#4b7258]"
            aria-hidden="true"
          >
            ◎
          </span>
          <p className="mb-6 text-[0.71rem] font-bold uppercase tracking-[0.14em] text-muted">
            Perto de quem precisa
          </p>
          <h2>
            Informação clara.
            <br />
            Apoio no território.
          </h2>
          <p>Conheça os tipos de unidade e consulte as fontes oficiais.</p>
          <span className="inline-block rounded-full border border-[#a8bda9] px-3 py-1 text-[0.68rem] text-[#48634d]">
            Protótipo acadêmico · v0.1
          </span>
        </aside>
      </section>
      <section aria-labelledby="network-title">
        <div className="mb-6 border-t border-line pt-7">
          <p className="mb-6 text-[0.71rem] font-bold uppercase tracking-[0.14em] text-muted">
            Entenda a rede
          </p>
          <h2 id="network-title">Cada unidade tem um papel</h2>
        </div>
        <div className="mb-5 grid gap-5 md:grid-cols-3">
          <article className="min-w-0 rounded-lg border border-line bg-surface p-6">
            <span className="text-xs text-muted">01 /</span>
            <h3>CRAS</h3>
            <p>
              Referência para proteção social básica e orientação sobre
              serviços, programas e benefícios.
            </p>
          </article>
          <article className="min-w-0 rounded-lg border border-line bg-surface p-6">
            <span className="text-xs text-muted">02 /</span>
            <h3>CREAS</h3>
            <p>
              Atendimento especializado a pessoas e famílias em situações de
              violação de direitos.
            </p>
          </article>
          <article className="min-w-0 rounded-lg border border-line bg-surface p-6">
            <span className="text-xs text-muted">03 /</span>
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
            <p className="text-2xl font-medium text-ink">
              {resource.data.total_units} unidades nas listas consultadas
            </p>
            <p>
              Busque pelo nome ou endereço e confira os contatos publicados pela
              Prefeitura.
            </p>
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

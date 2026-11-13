import { Link, NavLink, Outlet } from "react-router-dom";
import { useRouteFocus } from "../lib/hooks/useRouteFocus";
export function AppLayout() {
  useRouteFocus();
  return (
    <>
      <a
        className="absolute -top-28 left-5 z-10 bg-white p-3 focus:top-3"
        href="#conteudo"
      >
        Pular para o conteúdo
      </a>
      <header className="site-header">
        <Link to="/" className="brand" aria-label="Perto de Você, início">
          <span aria-hidden="true" className="brand-mark" /> perto de você.
        </Link>
        <nav aria-label="Principal" className="main-nav">
          <NavLink to="/" end>
            Início
          </NavLink>
          <NavLink to="/buscar">Buscar unidades</NavLink>
          <NavLink to="/orientacao">Orientação</NavLink>
          <NavLink to="/indicadores">Indicadores</NavLink>
        </nav>
      </header>
      <div className="project-strip">
        <div className="project-strip-inner">
          <span
            aria-hidden="true"
            className="h-1.5 w-1.5 rounded-full bg-[#b2602d]"
          />{" "}
          PROJETO CITIZENTECH{" "}
          <span className="project-note">
            Protótipo acadêmico · Não é um serviço oficial
          </span>
        </div>
      </div>
      <main id="conteudo" className="site-main">
        <Outlet />
      </main>
      <footer className="site-footer">
        <div className="flex flex-col justify-between gap-4 md:flex-row">
          <strong>Informação que aproxima.</strong>
          <span>Global Solution 2026.2 · FIAP</span>
        </div>
        <p className="mt-4 mb-1">
          Este protótipo não substitui o atendimento oficial e não garante
          benefícios ou vagas.
        </p>
        <a href="https://prefeitura.sp.gov.br/web/assistencia_social">
          Acessar a Secretaria Municipal de Assistência Social ↗
        </a>
      </footer>
    </>
  );
}

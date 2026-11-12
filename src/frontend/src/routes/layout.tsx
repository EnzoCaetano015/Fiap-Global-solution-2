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
      <header className="mx-auto flex min-h-24 max-w-[1260px] flex-col items-start justify-between gap-4 px-5 py-5 md:flex-row md:items-center md:px-10">
        <Link
          to="/"
          className="flex items-center gap-2 whitespace-nowrap text-2xl font-bold tracking-tight no-underline"
          aria-label="Perto de Você, início"
        >
          <span aria-hidden="true" className="text-3xl font-normal">
            ◎
          </span>{" "}
          perto de você.
        </Link>
        <nav
          aria-label="Principal"
          className="flex flex-wrap gap-6 text-sm [&_a]:border-b-2 [&_a]:border-transparent [&_a]:py-2 [&_a]:no-underline [&_a.active]:border-forest [&_a.active]:font-semibold"
        >
          <NavLink to="/" end>
            Início
          </NavLink>
          <NavLink to="/buscar">Buscar unidades</NavLink>
          <NavLink to="/orientacao">Orientação</NavLink>
          <NavLink to="/indicadores">Indicadores</NavLink>
        </nav>
      </header>
      <div className="border-y border-line">
        <div className="mx-auto flex max-w-[1180px] flex-wrap items-center gap-2 px-5 py-3 text-[0.66rem] font-bold tracking-widest md:px-10">
          <span
            aria-hidden="true"
            className="h-1.5 w-1.5 rounded-full bg-[#b2602d]"
          />{" "}
          PROJETO CITIZENTECH{" "}
          <span className="w-full text-xs font-normal tracking-normal md:ml-auto md:w-auto">
            Protótipo acadêmico · Não é um serviço oficial
          </span>
        </div>
      </div>
      <main
        id="conteudo"
        className="mx-auto min-h-[60vh] max-w-[1180px] px-5 pb-10 md:px-10 md:pb-16"
      >
        <Outlet />
      </main>
      <footer className="mx-auto max-w-[1180px] border-t border-line px-5 py-8 text-xs md:px-10">
        <div className="flex flex-col justify-between gap-4 md:flex-row">
          <strong className="text-base font-semibold">
            Informação que aproxima.
          </strong>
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

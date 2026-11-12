export function EmptyCatalog() {
  return (
    <div
      className="mt-7 rounded-lg border border-dashed border-[#b9c8b8] px-6 py-12 text-center [&>p]:mx-auto [&>p]:max-w-xl"
      role="status"
    >
      <span className="text-5xl leading-none text-muted" aria-hidden="true">
        ⌕
      </span>
      <h2>O catálogo está sendo preparado</h2>
      <p>
        A base oficial ainda não foi carregada. Endereços, contatos e resultados
        serão exibidos após a importação e revisão dos dados.
      </p>
      <span className="inline-block rounded-full border border-[#cdd9cf] px-3 py-1 text-[0.68rem] text-[#48634d]">
        Nenhum dado de demonstração
      </span>
    </div>
  );
}

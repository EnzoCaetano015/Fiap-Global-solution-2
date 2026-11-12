import { formatDate } from "../../lib/catalog";
import type { CatalogProvenanceProps } from "./CatalogProvenance.types";

export function CatalogProvenance({ metadata }: CatalogProvenanceProps) {
  if (metadata.status !== "loaded") return null;
  return (
    <section
      aria-label="Origem dos dados"
      className="mt-8 rounded-lg border border-line bg-panel p-6"
    >
      <h2 className="text-lg">Sobre estes dados</h2>
      <p className="mb-2 text-sm">
        Última coleta: <strong>{formatDate(metadata.collected_on)}</strong> ·
        Importação: {formatDate(metadata.loaded_on)}.
      </p>
      <p className="text-sm">
        Recorte das listas públicas da Prefeitura. Conferência documental, sem
        confirmação presencial ou telefônica. Confirme as informações antes de
        se deslocar.
      </p>
      <details className="text-sm">
        <summary className="cursor-pointer font-semibold">
          Fontes consultadas ({metadata.sources.length})
        </summary>
        <ul className="mt-4 space-y-2 pl-4">
          {metadata.sources.map((source) => (
            <li key={source.id}>
              <a className="break-words" href={source.url}>
                {source.notes?.split(" | ")[0] ?? "Lista oficial da Prefeitura"}
              </a>
              <span className="text-muted">
                {" "}
                · coleta {formatDate(source.collected_on)}
              </span>
            </li>
          ))}
        </ul>
      </details>
    </section>
  );
}

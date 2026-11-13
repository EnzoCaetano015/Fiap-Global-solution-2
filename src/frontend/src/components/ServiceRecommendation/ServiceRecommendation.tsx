import { SpeechControls } from "../SpeechControls/SpeechControls";
import { recommendationSpeechText } from "../../lib/speechText";
import { Link } from "react-router-dom";
import { catalogLink, typeLabel } from "../../lib/catalog";
import type { ServiceRecommendationProps } from "./ServiceRecommendation.types";

export function ServiceRecommendationCard({
  item,
  district,
}: ServiceRecommendationProps) {
  return (
    <article className="recommendation-card">
      <span className="type-badge">{typeLabel(item.type)}</span>
      <h2 className="mt-4">{item.title}</h2>
      <p>{item.description}</p>
      <p className="text-sm">
        <strong>Termos relacionados:</strong>{" "}
        {item.matched_terms.join(", ") ||
          "Correspondência com a descrição do serviço"}
      </p>
      <details className="mb-5 text-sm">
        <summary className="cursor-pointer font-semibold">
          Por que este tipo foi sugerido?
        </summary>
        <ul className="mt-3 list-disc space-y-2 pl-5">
          {item.reasons.map((reason) => (
            <li key={reason}>{reason}</li>
          ))}
        </ul>
      </details>
      <ul className="mb-5 space-y-1 text-sm">
        {item.sources.map((source, index) => (
          <li key={source}>
            <a href={source}>Fonte oficial {index + 1}</a>
          </li>
        ))}
      </ul>
      <p className="text-sm">
        {item.available_unit_count} registro(s) deste tipo no catálogo
        {district ? ` para o distrito ${district}` : ""}.
      </p>
      {item.available_unit_count > 0 ? (
        <Link className="button-primary" to={catalogLink(item.type, district)}>
          Consultar unidades deste tipo
        </Link>
      ) : (
        <p className="mb-0 text-sm font-semibold">
          Sem unidades registradas neste filtro.
        </p>
      )}
      <SpeechControls
        label="Ouvir orientação"
        text={recommendationSpeechText(item)}
      />
    </article>
  );
}

import type { UnitDetailsProps } from "./UnitDetails.types";
import { formatDate, typeLabel } from "../../lib/catalog";
import { unitSpeechText } from "../../lib/speechText";
import { SpeechControls } from "../SpeechControls/SpeechControls";
import { Icon } from "../ui/Icon";
export function UnitDetails({ unit }: UnitDetailsProps) {
  return (
    <article className="detail-sheet">
      <div className="detail-heading">
        <span className="type-badge">{typeLabel(unit.type)}</span>
        <h2>{unit.name}</h2>
        <p>{unit.description ?? "Descrição não informada"}</p>
        <SpeechControls
          label="Ouvir dados da unidade"
          text={unitSpeechText(unit)}
        />
      </div>
      <div className="detail-body">
        <dl className="detail-fields">
          {[
            ["Endereço", unit.address],
            ["Distrito", unit.district],
            ["Telefone", unit.phone],
            ["E-mail", unit.email],
            ["Horário", unit.opening_hours],
            ["Conferência documental", formatDate(unit.verified_on)],
          ].map(([label, value]) => (
            <div key={label}>
              <dt>{label}</dt>
              <dd>{value ?? "Não informado"}</dd>
            </div>
          ))}
        </dl>
        <div className="detail-source">
          <a
            className="inline-flex items-center gap-2 text-sm font-semibold"
            href={unit.source_url}
          >
            Consultar fonte oficial
            <Icon name="external" size={16} />
          </a>
          <p>
            A data indica conferência da publicação, sem contato telefônico ou
            visita. Confirme as informações com a unidade antes de se deslocar.
          </p>
        </div>
      </div>
    </article>
  );
}

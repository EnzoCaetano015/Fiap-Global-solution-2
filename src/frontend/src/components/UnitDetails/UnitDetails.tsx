import type { UnitDetailsProps } from "./UnitDetails.types";
import { formatDate, typeLabel } from "../../lib/catalog";
export function UnitDetails({ unit }: UnitDetailsProps) {
  return (
    <article className="min-w-0 rounded-lg border border-line bg-surface p-6">
      <span className="inline-block rounded-full border border-[#cdd9cf] px-3 py-1 text-[0.68rem] text-[#48634d]">
        {typeLabel(unit.type)}
      </span>
      <h2>{unit.name}</h2>
      <p>{unit.description ?? "Descrição não informada"}</p>
      <dl>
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
      <a className="mt-5 inline-block" href={unit.source_url}>
        Consultar fonte oficial
      </a>
      <p className="text-xs leading-relaxed text-muted">
        A data indica conferência da publicação, sem contato telefônico ou
        visita. Confirme as informações com a unidade antes de se deslocar.
      </p>
    </article>
  );
}

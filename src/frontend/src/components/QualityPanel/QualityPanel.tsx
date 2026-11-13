import type { QualityGroup } from "../../api/models/catalog.types";
import type { QualityPanelProps } from "./QualityPanel.types";
import { formatDate, typeLabel } from "../../lib/catalog";

const labels: Record<string, string> = {
  address: "Endereço",
  district: "Distrito",
  phone: "Telefone",
  email: "E-mail",
  opening_hours: "Horário",
  latitude: "Latitude",
  longitude: "Longitude",
  verified_on: "Conferência documental",
};
function FieldTable({ group }: { group: QualityGroup }) {
  return (
    <div
      className="quality-table-wrap"
      tabIndex={0}
      role="region"
      aria-label={`Tabela de qualidade: ${group.label}`}
    >
      <table className="quality-table">
        <caption className="sr-only">
          Completude de {group.label}: {group.total_units} registros
        </caption>
        <thead>
          <tr>
            <th scope="col">Campo</th>
            <th scope="col">Informados</th>
            <th scope="col">Ausentes</th>
            <th scope="col">Preenchimento</th>
          </tr>
        </thead>
        <tbody>
          {Object.entries(group.fields).map(([key, value]) => (
            <tr key={key} data-quality-field={key}>
              <th scope="row">{labels[key] ?? key}</th>
              <td>{value.present_count}</td>
              <td>{value.missing_count}</td>
              <td>
                <div className="completeness">
                  <span className="completeness-track" aria-hidden="true">
                    <span
                      style={{ width: `${(value.completeness ?? 0) * 100}%` }}
                    />
                  </span>
                  <span className="completeness-value">
                    {value.completeness === null
                      ? "—"
                      : `${Math.round(value.completeness * 100)}%`}
                  </span>
                </div>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
function GroupDetails({ group }: { group: QualityGroup }) {
  return (
    <details className="quality-group">
      <summary>
        {typeLabel(group.label)}{" "}
        <span className="font-normal text-muted">
          · {group.total_units} registros
        </span>
      </summary>
      <FieldTable group={group} />
      <p className="quality-caption">
        Conferências: {formatDate(group.oldest_verified_on)} a{" "}
        {formatDate(group.newest_verified_on)}. Sem data:{" "}
        {group.unknown_verified_on_count}.
      </p>
      {group.source_url ? (
        <a className="text-xs" href={group.source_url}>
          Consultar publicação da fonte
        </a>
      ) : null}
    </details>
  );
}
export function QualityPanel({ quality }: QualityPanelProps) {
  return (
    <section className="quality-section" aria-labelledby="quality-heading">
      <header>
        <p className="eyebrow">Completude e procedência</p>
        <h2 id="quality-heading">Qualidade dos dados</h2>
        <p>
          Campos preenchidos e ausentes nas listas consultadas. Estes
          indicadores medem a documentação do catálogo, não a cobertura
          territorial, vagas ou atendimento.
        </p>
      </header>
      {quality.status === "not_loaded" || !quality.summary ? (
        <p>Aguardando importação e revisão da base oficial.</p>
      ) : (
        <>
          <p className="quality-caption">
            Referência: {formatDate(quality.as_of)} · {quality.total_units}{" "}
            registros. Conferências de{" "}
            {formatDate(quality.summary.oldest_verified_on)} a{" "}
            {formatDate(quality.summary.newest_verified_on)}. Sem data:{" "}
            {quality.summary.unknown_verified_on_count}.
          </p>
          <FieldTable group={quality.summary} />
          <div className="space-y-8">
            <section>
              <h3>Por tipo de unidade</h3>
              {quality.by_type.map((group) => (
                <GroupDetails key={group.key} group={group} />
              ))}
            </section>
            <section>
              <h3>Por fonte consultada</h3>
              <div className="grid items-start gap-x-10 md:grid-cols-2">
                {quality.by_source.map((group) => (
                  <GroupDetails key={group.key} group={group} />
                ))}
              </div>
            </section>
          </div>
        </>
      )}
    </section>
  );
}

import { typeLabel } from "../../lib/catalog";
import type { TypeChartProps } from "./TypeChart.types";

export function TypeChart({ values }: TypeChartProps) {
  const entries = Object.entries(values);
  const max = Math.max(1, ...entries.map(([, count]) => count));
  const label = entries
    .map(([type, count]) => `${typeLabel(type)}: ${count}`)
    .join("; ");
  return (
    <figure
      className="mb-6 rounded-lg border border-line bg-surface p-6"
      aria-label={`Unidades por tipo. ${label}`}
    >
      <figcaption className="mb-6 text-lg font-semibold">
        Distribuição por tipo
      </figcaption>
      <div aria-hidden="true" className="space-y-5">
        {entries.map(([type, count]) => (
          <div key={type}>
            <div className="mb-2 flex justify-between text-sm">
              <span>{typeLabel(type)}</span>
              <strong>{count}</strong>
            </div>
            <div className="h-3 rounded-full bg-panel">
              <div
                className="h-3 rounded-full bg-forest"
                style={{ width: `${(count / max) * 100}%` }}
              />
            </div>
          </div>
        ))}
      </div>
      <p className="mt-5 mb-0 text-xs">
        Contagens do catálogo. A tabela abaixo apresenta os mesmos valores.
      </p>
    </figure>
  );
}

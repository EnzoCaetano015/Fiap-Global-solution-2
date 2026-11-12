import type { DistributionProps } from "./Distribution.types";
import { typeLabel } from "../../lib/catalog";
export function Distribution({ title, values }: DistributionProps) {
  return (
    <section className="min-w-0 rounded-lg border border-line bg-surface p-6">
      <h2>{title}</h2>
      <table aria-label={title}>
        <thead>
          <tr>
            <th scope="col">Grupo</th>
            <th scope="col">Unidades</th>
          </tr>
        </thead>
        <tbody>
          {Object.entries(values).map(([label, count]) => (
            <tr key={label}>
              <th scope="row">{typeLabel(label)}</th>
              <td>{count}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </section>
  );
}

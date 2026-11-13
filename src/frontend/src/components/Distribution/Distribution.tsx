import type { DistributionProps } from "./Distribution.types";
import { typeLabel } from "../../lib/catalog";
export function Distribution({ title, values }: DistributionProps) {
  return (
    <section className="data-panel">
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

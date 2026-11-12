import { Link } from "react-router-dom";
import type { UnitCardProps } from "./UnitCard.types";
export function UnitCard({ unit }: UnitCardProps) {
  return (
    <article className="min-w-0 rounded-lg border border-line bg-surface p-6">
      <span className="inline-block rounded-full border border-[#cdd9cf] px-3 py-1 text-[0.68rem] text-[#48634d]">
        {unit.type.replace("_", " ")}
      </span>
      <h2>
        <Link to={`/unidades/${unit.id}`}>{unit.name}</Link>
      </h2>
      <p>{unit.district ?? "Distrito não informado"}</p>
      <p>{unit.address ?? "Endereço não informado"}</p>
    </article>
  );
}

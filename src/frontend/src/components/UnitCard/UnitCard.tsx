import { Link } from "react-router-dom";
import type { UnitCardProps } from "./UnitCard.types";
import { Icon } from "../ui/Icon";
export function UnitCard({ unit }: UnitCardProps) {
  return (
    <article className="unit-card">
      <span className="type-badge">{unit.type.replace("_", " ")}</span>
      <h2>
        <Link to={`/unidades/${unit.id}`}>{unit.name}</Link>
      </h2>
      <p className="unit-address">
        <Icon name="pin" size={17} />
        <span>{unit.address ?? "Endereço não informado"}</span>
      </p>
      <div className="unit-card-footer">
        <span>{unit.district ?? "Distrito não informado"}</span>
        <Icon name="arrow" size={17} />
      </div>
    </article>
  );
}

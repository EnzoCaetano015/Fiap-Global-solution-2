import type { Unit } from "../api/models/catalog.types";
import type { ServiceRecommendation } from "../api/models/recommendations.types";

export function unitSpeechText(unit: Unit): string {
  return [
    unit.name,
    unit.description,
    unit.address ? `Endereço: ${unit.address}` : "Endereço não informado.",
    unit.district ? `Distrito: ${unit.district}` : "Distrito não informado.",
    unit.phone ? `Telefone: ${unit.phone}` : "Telefone não informado.",
    unit.email ? `E-mail: ${unit.email}` : "E-mail não informado.",
    unit.opening_hours
      ? `Horário: ${unit.opening_hours}`
      : "Horário não informado.",
    "Confirme as informações com a unidade antes de se deslocar.",
  ]
    .filter(Boolean)
    .join(". ");
}
export function recommendationSpeechText(item: ServiceRecommendation): string {
  return [
    item.title,
    item.description,
    ...item.reasons,
    `${item.available_unit_count} registros deste tipo no catálogo.`,
    "Orientação informativa. Não garante benefícios, vagas ou atendimento.",
  ].join(". ");
}

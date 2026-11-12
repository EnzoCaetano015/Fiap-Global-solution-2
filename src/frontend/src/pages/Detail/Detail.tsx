import { Link } from "react-router-dom";
import { PageTitle } from "../../components/ui/PageTitle";
import { Failure, Loading } from "../../components/ui/RequestState";
import { UnitDetails } from "../../components/UnitDetails/UnitDetails";
import { useDetailPage } from "./Detail.hook";
export function Detail() {
  const { resource, retry, missing } = useDetailPage();
  return (
    <>
      <Link className="mt-8 inline-block text-sm" to="/buscar">
        ← Voltar para a busca
      </Link>
      <PageTitle eyebrow="Rede de assistência" title="Detalhes da unidade" />
      {resource.state === "loading" ? (
        <Loading />
      ) : resource.state === "error" ? (
        missing ? (
          <div className="mt-7 rounded-lg border border-dashed border-[#b9c8b8] px-6 py-12 text-center [&>p]:mx-auto [&>p]:max-w-xl">
            <h2>Unidade não encontrada</h2>
            <p>
              Esse identificador não está disponível no catálogo consultado.
              Volte à busca para encontrar uma unidade.
            </p>
          </div>
        ) : (
          <Failure retry={retry} />
        )
      ) : (
        <UnitDetails unit={resource.data} />
      )}
    </>
  );
}

import { Link } from "react-router-dom";
import { PageTitle } from "../../components/ui/PageTitle";
export function NotFound() {
  return (
    <>
      <PageTitle
        eyebrow="Página indisponível"
        title="Este caminho não foi encontrado"
      />
      <Link className="button-primary" to="/">
        Voltar ao início
      </Link>
    </>
  );
}

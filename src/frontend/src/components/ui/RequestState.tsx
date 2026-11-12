import { Button } from "./Button";
export function Loading() {
  return (
    <p role="status" className="py-10">
      Consultando o catálogo…
    </p>
  );
}
export function Failure({ retry }: { retry: () => void }) {
  return (
    <div role="alert" className="py-10">
      <h2>Não foi possível carregar as informações</h2>
      <p>Verifique sua conexão ou tente novamente em instantes.</p>
      <Button variant="secondary" onClick={retry}>
        Tentar novamente
      </Button>
    </div>
  );
}

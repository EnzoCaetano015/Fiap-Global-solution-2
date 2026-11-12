import { useCallback, useEffect, useRef, useState } from "react";
import type { ChangeEvent, FormEvent, MouseEvent } from "react";
import { useRecommendationMutation } from "../../api/controllers/recommendations.controller";
import { useMetadataQuery } from "../../api/controllers/catalog.controller";
import { useQueryResource } from "../../lib/hooks/useQueryResource";

const EXAMPLES = [
  {
    id: "registration",
    label: "Cadastro Único",
    text: "Preciso atualizar meu Cadastro Único.",
  },
  {
    id: "rights",
    label: "Violação de direitos",
    text: "Busco orientação sobre violência física.",
  },
  {
    id: "street",
    label: "Situação de rua",
    text: "Estou sem teto e preciso de orientação.",
  },
];
export function useOrientationPage() {
  const [need, setNeed] = useState("");
  const [district, setDistrict] = useState("");
  const [submittedDistrict, setSubmittedDistrict] = useState<string | null>(
    null,
  );
  const [validation, setValidation] = useState("");
  const active = useRef<AbortController | null>(null);
  const mutation = useRecommendationMutation();
  const { mutateAsync, reset } = mutation;
  const metadata = useQueryResource(useMetadataQuery());
  useEffect(
    () => () => {
      active.current?.abort();
    },
    [],
  );
  const changeNeed = useCallback(
    (event: ChangeEvent<HTMLTextAreaElement>) => {
      setNeed(event.currentTarget.value);
      setValidation("");
      reset();
    },
    [reset],
  );
  const changeDistrict = useCallback(
    (event: ChangeEvent<HTMLSelectElement>) => {
      setDistrict(event.currentTarget.value);
      reset();
    },
    [reset],
  );
  const chooseExample = useCallback(
    (event: MouseEvent<HTMLButtonElement>) => {
      const example = EXAMPLES.find(
        (item) => item.id === event.currentTarget.dataset.example,
      );
      if (example) {
        setNeed(example.text);
        setValidation("");
        reset();
      }
    },
    [reset],
  );
  const run = useCallback(async () => {
    if (active.current) return;
    const text = need.trim();
    if (!text) {
      setValidation("Descreva sua necessidade em poucas palavras.");
      return;
    }
    const controller = new AbortController();
    active.current = controller;
    setValidation("");
    setSubmittedDistrict(district || null);
    try {
      await mutateAsync({
        payload: { need: text, ...(district ? { district } : {}) },
        signal: controller.signal,
      });
    } catch {
      /* Transport errors are represented in mutation state, without logging the text. */
    } finally {
      if (active.current === controller) active.current = null;
    }
  }, [need, district, mutateAsync]);
  const submit = useCallback(
    (event: FormEvent<HTMLFormElement>) => {
      event.preventDefault();
      void run();
    },
    [run],
  );
  const retry = useCallback(() => {
    void run();
  }, [run]);
  const clear = useCallback(() => {
    setNeed("");
    setDistrict("");
    setSubmittedDistrict(null);
    setValidation("");
    reset();
  }, [reset]);
  const errorMessage =
    mutation.error?.status === 503
      ? mutation.error.reason === "catalog_not_loaded"
        ? "O catálogo está temporariamente indisponível para orientação."
        : "A orientação está temporariamente indisponível. Você ainda pode consultar o catálogo."
      : mutation.error?.status === 422
        ? "Revise o texto informado e consulte novamente."
        : "Não foi possível carregar a orientação. Tente novamente em instantes.";
  const options =
    metadata.resource.state === "ready" ? metadata.resource.data : null;
  return {
    need,
    district,
    submittedDistrict,
    validation,
    changeNeed,
    changeDistrict,
    chooseExample,
    submit,
    retry,
    clear,
    pending: mutation.isPending,
    result: mutation.data,
    error: mutation.isError,
    errorMessage,
    examples: EXAMPLES,
    options,
    metadata,
  };
}

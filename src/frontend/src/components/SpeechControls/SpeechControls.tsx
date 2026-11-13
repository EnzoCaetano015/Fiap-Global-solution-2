import { useSpeech } from "../../lib/hooks/useSpeech";
import { Icon } from "../ui/Icon";
import type { SpeechControlsProps } from "./SpeechControls.types";

export function SpeechControls({
  text,
  label,
}: SpeechControlsProps) {
  const { available, speaking, error, speak, stop } = useSpeech(text);
  return (
    <div className="speech-controls">
      <button
        type="button"
        className="speech-button"
        disabled={!available}
        onClick={speaking ? stop : speak}
      >
        <Icon name={speaking ? "stop" : "sound"} size={17} />
        {speaking ? "Parar leitura" : label}
      </button>
      {!available ? (
        <span className="speech-note">
          Voz local em português indisponível neste navegador.
        </span>
      ) : null}
      <span aria-live="polite" className={error ? "speech-note" : "sr-only"}>
        {error ?? (speaking ? "Leitura em andamento." : "")}
      </span>
    </div>
  );
}

import { useCallback, useEffect, useRef, useState } from "react";

// One utterance across controls. Contains public text only; never a citizen query.
let stopActive: (() => void) | null = null;

export function useSpeech(text: string) {
  const [voice, setVoice] = useState<SpeechSynthesisVoice | null>(null);
  const [speaking, setSpeaking] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const owned = useRef<SpeechSynthesisUtterance | null>(null);
  const stop = useCallback(() => {
    if (!owned.current) return;
    owned.current.onend = null;
    owned.current.onerror = null;
    owned.current = null;
    window.speechSynthesis.cancel();
    stopActive = null;
    setSpeaking(false);
  }, []);
  useEffect(() => {
    if (
      typeof window === "undefined" ||
      typeof window.speechSynthesis?.getVoices !== "function" ||
      typeof window.SpeechSynthesisUtterance !== "function"
    )
      return;
    const synth = window.speechSynthesis;
    const update = () => {
      const voices = synth
        .getVoices()
        .filter((v) => v.localService === true && /^pt(?:-|$)/i.test(v.lang));
      voices.sort(
        (a, b) =>
          Number(/^pt-BR$/i.test(b.lang)) - Number(/^pt-BR$/i.test(a.lang)) ||
          a.name.localeCompare(b.name),
      );
      if (!voices.length) stop();
      setVoice(voices[0] ?? null);
    };
    update();
    synth.addEventListener("voiceschanged", update);
    return () => {
      synth.removeEventListener("voiceschanged", update);
      stop();
    };
  }, [stop]);
  useEffect(() => {
    stop();
    setError(null);
  }, [text, stop]);
  const speak = useCallback(() => {
    if (!voice || !text.trim()) return;
    stopActive?.();
    setError(null);
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.voice = voice;
    utterance.lang = voice.lang;
    utterance.rate = 0.95;
    owned.current = utterance;
    stopActive = stop;
    const finish = () => {
      if (owned.current !== utterance) return;
      owned.current = null;
      stopActive = null;
      setSpeaking(false);
    };
    utterance.onend = finish;
    utterance.onerror = () => {
      if (owned.current !== utterance) return;
      finish();
      setError(
        "Não foi possível reproduzir a leitura. Tente novamente ou consulte o texto.",
      );
    };
    try {
      setSpeaking(true);
      window.speechSynthesis.speak(utterance);
    } catch {
      finish();
      setError(
        "Não foi possível reproduzir a leitura. Tente novamente ou consulte o texto.",
      );
    }
  }, [voice, text, stop]);
  return { available: voice !== null, speaking, error, speak, stop };
}

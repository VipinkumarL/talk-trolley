import { Mic, MicOff, Loader2, Volume2 } from "lucide-react";

export default function Orb({ state, onClick, listening }) {
  const icon = state === "processing" ? <Loader2 size={32} className="orb-spin" />
    : state === "speaking" ? <Volume2 size={32} />
    : listening ? <MicOff size={32} /> : <Mic size={32} />;
  return (
    <button className={`orb orb-${state}`} onClick={onClick} type="button" aria-label={listening ? "Stop listening" : "Start voice input"}>
      <span className="orb-ring r1" /><span className="orb-ring r2" /><span className="orb-ring r3" />
      <span className="orb-core">{icon}</span>
    </button>
  );
}

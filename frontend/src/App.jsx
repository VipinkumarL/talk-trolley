import { useCallback, useEffect, useMemo, useState } from "react";
import { ArrowUp, Check, AlertCircle, RotateCcw, Sparkles, Mic } from "lucide-react";
import { api } from "./api";
import { speak, useSpeech } from "./hooks/useSpeech";
import Orb from "./components/Orb";
import LanguagePicker from "./components/LanguagePicker";
import ListPanel from "./components/ListPanel";
import ComparisonScreen from "./components/ComparisonScreen";
import CheckoutSheet from "./components/CheckoutSheet";

const DEMO_PHRASES = [
  "2 litre doodh, ek bread, 10 eggs, tomato 1 kilo beku",
  "remove bread",
  "make milk three litres",
  "compare my basket",
];

export default function App() {
  const [sessionId] = useState(() => {
    const saved = window.sessionStorage.getItem("talk-trolley-session");
    if (saved) return saved;
    const created = window.crypto?.randomUUID?.() || `tt-${Date.now()}`;
    window.sessionStorage.setItem("talk-trolley-session", created);
    return created;
  });
  const [language, setLanguage] = useState("en");
  const [voiceState, setVoiceState] = useState("idle");
  const [health, setHealth] = useState(null);
  const [items, setItems] = useState([]);
  const [comparison, setComparison] = useState(null);
  const [selectedRetailer, setSelectedRetailer] = useState(null);
  const [handoff, setHandoff] = useState(null);
  const [transcript, setTranscript] = useState("");
  const [input, setInput] = useState("");
  const [assistantMessage, setAssistantMessage] = useState("Hi! Tell me what groceries you need. You can mix English, Hindi and Kannada.");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  const onSpeechError = useCallback((message) => {
    setError(message);
    setVoiceState("idle");
  }, []);

  const sendTranscript = useCallback(async (rawText) => {
    const clean = rawText.trim();
    if (!clean || busy) return;
    setError("");
    setTranscript(clean);
    setBusy(true);
    setVoiceState("processing");
    setInput("");
    try {
      const result = await api.converse({ session_id: sessionId, transcript: clean, language });
      setItems(result.list || []);
      setAssistantMessage(result.assistant_message || "Done.");
      if (result.comparison) setComparison(result.comparison);
      if (result.intent === "compare") setSelectedRetailer(null);
      setSelectedRetailer(result.selected_retailer || null);
      if (result.state === "awaiting_confirmation") setSelectedRetailer(result.selected_retailer || result.parsed?.retailer || result.comparison?.recommended_platform || null);
      if (result.state === "handoff_ready") {
        const retailer = result.selected_retailer || result.comparison?.recommended_platform;
        const quote = result.comparison?.platforms?.find((entry) => entry.platform === retailer);
        setHandoff({ retailer: retailer === "zepto" ? "Zepto" : "Swiggy Instamart", quote });
      }
      setVoiceState(result.state === "awaiting_confirmation" ? "confirming" : "speaking");
      speak(result.assistant_message, language);
      if (result.state !== "awaiting_confirmation") window.setTimeout(() => setVoiceState("idle"), 1800);
    } catch (requestError) {
      setError(requestError.message || "Could not reach the TalkTrolley backend.");
      setVoiceState("idle");
    } finally {
      setBusy(false);
    }
  }, [busy, language, sessionId]);

  const onSpeechTranscript = useCallback((text, isFinal) => {
    setTranscript(text);
    if (isFinal) sendTranscript(text);
  }, [sendTranscript]);

  const speech = useSpeech({ language, onTranscript: onSpeechTranscript, onError: onSpeechError });

  useEffect(() => {
    api.health().then(setHealth).catch((requestError) => setError(requestError.message));
    api.getList(sessionId).then((session) => {
      setItems(session.items || []);
      if (session.last_comparison) setComparison(session.last_comparison);
      if (session.state === "awaiting_confirmation") setSelectedRetailer(session.selected_retailer || null);
      if (session.state === "handoff_ready" && session.selected_retailer) {
        const quote = session.last_comparison?.platforms?.find((entry) => entry.platform === session.selected_retailer);
        setHandoff({ retailer: session.selected_retailer === "zepto" ? "Zepto" : "Swiggy Instamart", quote });
      }
    }).catch(() => {});
  }, [sessionId]);

  useEffect(() => {
    if (!speech.listening && voiceState === "listening" && !busy) setVoiceState("idle");
  }, [speech.listening, voiceState, busy]);

  const orbState = busy ? "processing" : speech.listening ? "listening" : voiceState;
  const orbCopy = useMemo(() => ({
    idle: ["Tap to talk", "Tell TalkTrolley what you need for your kitchen."],
    listening: ["Listening…", "Speak naturally. Mix English, हिंदी or ಕನ್ನಡ."],
    processing: ["Thinking…", "Turning your words into a grocery list."],
    confirming: ["Waiting for your OK", "Review the chosen retailer and approve the handoff."],
    speaking: ["TalkTrolley is speaking", "Your list has been updated."],
  }[orbState] || ["Tap to talk", "Tell TalkTrolley what you need."]), [orbState]);

  const startVoice = () => {
    if (speech.listening) speech.stop();
    else {
      setError("");
      setVoiceState("listening");
      speech.start();
    }
  };

  const compareBasket = async () => {
    if (!items.length || busy) return;
    setBusy(true); setVoiceState("processing"); setError("");
    try {
      const result = await api.compare(sessionId, "cheapest");
      setComparison(result); setSelectedRetailer(null); setAssistantMessage(result.recommendation_reason);
      setVoiceState("speaking"); speak(result.recommendation_reason, language);
    } catch (requestError) { setError(requestError.message); setVoiceState("idle"); }
    finally { setBusy(false); window.setTimeout(() => setVoiceState("idle"), 1600); }
  };

  const chooseRetailer = (retailer) => sendTranscript(`go with ${retailer}`);
  const approveHandoff = () => sendTranscript("yes, continue");

  const editItem = async (item, delta) => {
    const quantity = Math.max(0, Number(item.quantity) + delta);
    const operation = quantity === 0 ? "remove" : "update";
    const updated = { ...item, quantity };
    try {
      const result = await api.updateItem(sessionId, operation, updated);
      setItems(result.items || []);
      setComparison(null);
      setSelectedRetailer(null);
    } catch (requestError) { setError(requestError.message); }
  };

  const removeItem = async (item) => {
    try {
      const result = await api.updateItem(sessionId, "remove", item);
      setItems(result.items || []); setComparison(null); setSelectedRetailer(null);
    } catch (requestError) { setError(requestError.message); }
  };

  const resetDemo = () => {
    window.sessionStorage.removeItem("talk-trolley-session");
    window.location.reload();
  };

  return (
    <main className="app app-shell">
      <header className="topbar app-topbar">
        <div className="brand"><span className="brand-dot" /><span>TalkTrolley</span><span className="beta-tag">BETA</span></div>
        <div className="topbar-actions"><LanguagePicker value={language} onChange={setLanguage} /><button className="icon-btn reset-btn" onClick={resetDemo} title="Reset demo" aria-label="Reset demo"><RotateCcw size={17} /></button></div>
      </header>

      <section className="hero-grid">
        <div className="voice-column">
          <div className="hero-kicker"><Sparkles size={14} /> YOUR VOICE-FIRST GROCERY ASSISTANT</div>
          <Orb state={orbState} onClick={startVoice} listening={speech.listening} />
          <h1 className="state-title">{orbCopy[0]}</h1>
          <p className="state-hint">{orbCopy[1]}</p>
          <div className="live-transcript" aria-live="polite">{transcript ? <><span>You said</span> “{transcript}”</> : <span>English · हिंदी · ಕನ್ನಡ · Kanglish</span>}</div>
          {!speech.supported && <p className="speech-note"><Mic size={13} /> Voice input is not supported here. Use the text box below.</p>}
        </div>

        <div className="conversation-column">
          <section className="assistant-card">
            <div className="assistant-heading"><div className="assistant-avatar"><Sparkles size={17} /></div><div><strong>TalkTrolley</strong><span>Your shopping companion</span></div><span className="online-dot" /></div>
            <p>{assistantMessage}</p>
            {selectedRetailer && <div className="approval-strip"><div><strong>Continue with {selectedRetailer === "zepto" ? "Zepto" : "Instamart"}?</strong><span>Review the simulated total before handoff.</span></div><button className="primary-button compact-button" onClick={approveHandoff} disabled={busy}><Check size={14} /> Yes, continue</button></div>}
          </section>
          <form className="composer" onSubmit={(event) => { event.preventDefault(); sendTranscript(input); }}>
            <input value={input} onChange={(event) => setInput(event.target.value)} placeholder="Try: 2 litre doodh, 10 eggs…" aria-label="Type your grocery request" disabled={busy} />
            <button type="submit" className="send-button" disabled={!input.trim() || busy} aria-label="Send message"><ArrowUp size={19} /></button>
          </form>
          <div className="try-phrases"><span>TRY SAYING</span>{DEMO_PHRASES.map((phrase) => <button key={phrase} onClick={() => sendTranscript(phrase)} disabled={busy}>{phrase}</button>)}</div>
        </div>
      </section>

      {error && <div className="error-banner"><AlertCircle size={16} /> {error}</div>}

      <div className="content-grid">
        <ListPanel items={items} onChangeQuantity={editItem} onRemove={removeItem} onCompare={compareBasket} busy={busy} />
        <section className="how-card"><span className="eyebrow">HOW IT WORKS</span><h3>One conversation.<br />A smarter basket.</h3><div className="how-step"><span>01</span><p><strong>Build</strong> your list naturally in your language.</p></div><div className="how-step"><span>02</span><p><strong>Compare</strong> complete baskets and fees.</p></div><div className="how-step"><span>03</span><p><strong>Approve</strong> a retailer handoff. You stay in control.</p></div></section>
      </div>

      {comparison && <ComparisonScreen comparison={comparison} onChoose={chooseRetailer} selectedRetailer={selectedRetailer} />}

      <footer className="status app-status">
        <span className={health ? "pill pill-good" : "pill pill-bad"}>{health ? "Backend connected" : "Connecting to backend"}</span>
        <span className="pill">Rule-based demo</span>
        <span className="pill pill-sim">Simulated retailer data</span>
        <span className="footer-honesty">No live prices · No real cart · No payment</span>
      </footer>
      <CheckoutSheet handoff={handoff} onClose={() => setHandoff(null)} />
    </main>
  );
}

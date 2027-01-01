import { useEffect, useMemo, useState } from "react";
import { Activity, ArrowUpRight, Bot, CheckCircle2, Clock3, Leaf, Loader2, MapPin, Send, Sparkles, Wind } from "lucide-react";
import { Link } from "react-router-dom";
import { api, aqiCategory, aqiColor, INDIA_CITIES_MOCK } from "../lib/api";

type City = { name: string; latitude: number; longitude: number; aqi?: number | null; source?: string; updated_at?: string | null };
type Reply = { answer: string; recommendations: string[]; aqi: number | null; category: string | null; source: string; updated_at: string | null; disclaimer: string };
type Message = { role: "assistant" | "user"; text: string; reply?: Reply };

const starters = ["Is it safe to exercise outdoors today?", "How can I reduce my exposure on my commute?", "What does today's AQI mean for my family?"];

export default function UrbanAssistant() {
  const [cities, setCities] = useState<City[]>(INDIA_CITIES_MOCK.map(item => ({ ...item, source: "Bundled example (not a current observation)", updated_at: null })));
  const [city, setCity] = useState("Delhi");
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState<Message[]>([{ role: "assistant", text: "Hi, I’m your urban air quality assistant. Choose a city or ask about today’s air, health precautions, or ways to reduce exposure. I’ll make clear when information is sample data." }]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [dataStatus, setDataStatus] = useState("Bundled examples · checking data service");

  useEffect(() => {
    let active = true;
    Promise.all([api.cities(), api.mapData("aqi")]).then(([cityResult, mapResult]) => {
      if (!active) return;
      if (!Array.isArray(cityResult.cities) || !Array.isArray(mapResult.data)) throw new Error("Invalid data response");
      const byCity = new Map<string, { aqi?: unknown; source?: string; updated_at?: string | null }>(
        mapResult.data.map((item: { city: string; aqi?: unknown; source?: string; updated_at?: string | null }) => [item.city, item]),
      );
      const merged = cityResult.cities.map((item: City) => {
        const reading = byCity.get(item.name);
        const value = reading?.aqi;
        return {
          ...item,
          aqi: typeof value === "number" && Number.isFinite(value) && value >= 0 && value <= 500 ? value : null,
          source: reading?.source ?? mapResult.source ?? "Dataset source unverified",
          updated_at: reading?.updated_at ?? null,
        };
      });
      if (merged.length) {
        setCities(merged);
        setDataStatus(mapResult.source ?? "Dataset source unverified");
      }
    }).catch(() => {
      if (active) setDataStatus("Data service unavailable · bundled examples only");
    });
    return () => { active = false; };
  }, []);

  const selected = useMemo(() => cities.find((item) => item.name === city), [cities, city]);
  const currentAqi = selected?.aqi;

  async function sendMessage(text = question) {
    const message = text.trim().slice(0, 500);
    if (!message || loading) return;
    setError("");
    setMessages((items) => [...items.slice(-19), { role: "user", text: message }]);
    setQuestion("");
    setLoading(true);
    try {
      const result = await api.assistant({ city, question: message });
      if (typeof result.answer !== "string" || !Array.isArray(result.recommendations) || typeof result.source !== "string") throw new Error("Invalid assistant response");
      setMessages((items) => [...items.slice(-19), { role: "assistant", text: result.answer, reply: result }]);
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Assistant is unavailable. Please try again.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="assistant-page animate-fadeIn">
      <header className="assistant-header">
        <div>
          <div className="assistant-eyebrow"><Sparkles size={14} /> YOUR CITY, MADE CLEARER</div>
          <h1>Urban air quality <span>assistant</span></h1>
          <p>Understand local air conditions and get practical, health-aware guidance for your day.</p>
        </div>
        <label className="assistant-city-select"><MapPin size={17} /><span className="sr-only">Choose city</span><select aria-label="Choose city" value={city} onChange={(event) => setCity(event.target.value)}>{cities.map((item) => <option key={item.name} value={item.name}>{item.name}</option>)}</select></label>
      </header>

      <section className="assistant-overview" aria-label="Selected city air quality">
        <div className="assistant-aqi" style={{ borderColor: (currentAqi == null ? "#94a3b8" : aqiColor(currentAqi)) }}>
          <span className="assistant-label">{city} · CITY SNAPSHOT</span>
          <div className="assistant-aqi-value" style={{ color: (currentAqi == null ? "#94a3b8" : aqiColor(currentAqi)) }}>{currentAqi ?? "—"}</div>
          <span className="assistant-label">{selected?.source ?? dataStatus}</span>
          <span className="assistant-label">{selected?.updated_at ? `Dataset timestamp: ${new Date(selected.updated_at).toLocaleString()}` : "No observation timestamp"}</span>
          <span className="assistant-category" style={{ color: (currentAqi == null ? "#94a3b8" : aqiColor(currentAqi)) }}>{currentAqi == null ? "No reading available" : aqiCategory(currentAqi)}</span>
        </div>
        <div className="assistant-overview-copy"><div className="assistant-icon"><Wind size={20} /></div><div><h2>Make a plan that fits your day</h2><p>Ask about outdoor activity, commuting, sensitive groups, or what the AQI categories mean. Guidance is general—not a medical diagnosis.</p></div></div>
        <div className="assistant-data-note"><Activity size={15} /><span>{dataStatus}. Check local official advisories for current or urgent decisions.</span></div>
      </section>

      <div className="assistant-workspace">
        <section className="assistant-chat glass-card" aria-label="Conversation with air quality assistant">
          <div className="assistant-chat-top"><div className="assistant-bot-mark"><Bot size={19} /></div><div><strong>City air guide</strong><span><i /> Ready to help · {city}</span></div><span className="assistant-private"><CheckCircle2 size={13} /> No account needed</span></div>
          <div className="assistant-messages" aria-live="polite">
            {messages.map((item, index) => <article key={`${item.role}-${index}`} className={`assistant-message ${item.role}`}>
              {item.role === "assistant" && <div className="assistant-avatar"><Bot size={15} /></div>}
              <div className="assistant-bubble"><p>{item.text}</p>{item.reply && <><ul>{item.reply.recommendations.map((tip) => <li key={tip}>{tip}</li>)}</ul><div className="assistant-response-meta"><span><Clock3 size={12} /> {item.reply.updated_at ? new Date(item.reply.updated_at).toLocaleString() : "No observation timestamp"}</span><span>{item.reply.source}</span></div></>}</div>
            </article>)}
            {loading && <div className="assistant-typing"><Loader2 size={16} className="assistant-spin" /> Checking city context…</div>}
          </div>
          {error && <div className="assistant-error" role="alert">{error}</div>}
          {messages.length < 3 && <div className="assistant-starters"><span>Try asking</span>{starters.map((starter) => <button key={starter} onClick={() => void sendMessage(starter)}>{starter}<ArrowUpRight size={13} /></button>)}</div>}
          <form className="assistant-composer" onSubmit={(event) => { event.preventDefault(); void sendMessage(); }}><textarea aria-label="Ask about air quality" rows={1} maxLength={500} placeholder="Ask a question about your city’s air…" value={question} onChange={(event) => setQuestion(event.target.value)} onKeyDown={(event) => { if (event.key === "Enter" && !event.shiftKey) { event.preventDefault(); void sendMessage(); } }} /><button aria-label="Send message" disabled={!question.trim() || loading}><Send size={17} /></button></form>
          <div className="assistant-composer-hint">Enter to send · Shift + Enter for a new line <span>{question.length}/500</span></div>
        </section>

        <aside className="assistant-side">
          <div className="assistant-side-card glass-card"><div className="assistant-side-title"><Leaf size={17} color="#45c99a" /><h3>Small steps, real impact</h3></div><p>Choose cleaner trips, reduce idling, and follow your city’s official air-quality alerts.</p><div className="assistant-side-link"><Link to="/aqi-map">Explore city readings <ArrowUpRight size={14} /></Link></div></div>
          <div className="assistant-side-card assistant-trust"><div className="assistant-side-title"><CheckCircle2 size={17} color="#60a5fa" /><h3>Transparent by design</h3></div><p>Recommendations are based on the selected city’s available readings and general public-health guidance.</p><div className="assistant-trust-note">{dataStatus}</div></div>
          <div className="assistant-disclaimer">Air quality information is educational and not a substitute for clinical advice or official emergency guidance.</div>
        </aside>
      </div>
    </div>
  );
}

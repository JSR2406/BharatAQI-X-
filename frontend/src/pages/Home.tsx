import { useMemo, useState } from "react";
import { ArrowRight, ArrowUpRight, Search, Wind, Info, Map, Activity } from "lucide-react";
import { Link } from "react-router-dom";
import { aqiColor, aqiCategory, INDIA_CITIES_MOCK } from "../lib/api";

const mean = Math.round(INDIA_CITIES_MOCK.reduce((sum, c) => sum + c.aqi, 0) / INDIA_CITIES_MOCK.length);
const over200 = INDIA_CITIES_MOCK.filter(c => c.aqi > 200).length;
const bands = [
  ["Good", 50], ["Satisfactory", 100], ["Moderate", 200], ["Poor", 300], ["Very Poor", 400], ["Severe", 500],
] as const;
const sampleCity = [...INDIA_CITIES_MOCK].sort((a,b) => b.aqi-a.aqi)[0];

export default function Home() {
  const [query, setQuery] = useState("");
  const [order, setOrder] = useState("highest");
  const cities = useMemo(() => INDIA_CITIES_MOCK
    .filter(city => city.name.toLowerCase().includes(query.trim().toLowerCase()))
    .sort((a,b) => order === "highest" ? b.aqi-a.aqi : order === "lowest" ? a.aqi-b.aqi : a.name.localeCompare(b.name)), [query,order]);

  return (
    <div className="atlas-page animate-fadeIn">
      <div className="atlas-kicker"><span>01 / AIR QUALITY OVERVIEW</span><span className="prototype-label"><span /> SAMPLE DATASET</span></div>
      <header className="atlas-hero">
        <div className="atlas-copy">
          <p className="eyebrow">Environmental intelligence · India</p>
          <h1>Read the air.<br/><em>Understand the data.</em></h1>
          <p>Explore how air-quality indicators vary across cities, inspect pollutant maps, and trace where every reading comes from.</p>
          <Link to="/aqi-map" className="atlas-primary">Explore the AQI map <ArrowRight size={18}/></Link>
        </div>
        <div className="atlas-visual">
          <svg aria-hidden="true" viewBox="0 0 320 300" className="atmospheric-mark">
            <defs><pattern id="grid" width="16" height="16" patternUnits="userSpaceOnUse"><path d="M16 0H0V16" stroke="#a4cfbc" opacity=".09" fill="none"/></pattern></defs>
            <rect x="0" y="0" width="320" height="300" fill="url(#grid)"/>
            {[0,1,2,3,4,5,6].map(i => <ellipse key={i} cx="160" cy="148" rx={40+i*17} ry={24+i*13} transform="rotate(-32 160 148)" fill="none" stroke={i===2?"#e6c28f":"#a8d4be"} opacity={.56-i*.055} strokeWidth="1.25"/>)}
            <circle cx="160" cy="148" r="6" fill="#e6c28f"/><circle cx="160" cy="148" r="20" stroke="#e6c28f" fill="none" opacity=".65"/>
            <path d="M160 25V275 M30 148H290" stroke="#a8d4be" opacity=".18" strokeDasharray="3 6"/>
          </svg>
          <div className="atlas-display"><span>Highest bundled example · {sampleCity.name}</span><strong>{sampleCity.aqi}<small> AQI</small></strong><span>{aqiCategory(sampleCity.aqi)} · illustrative value</span></div>
          <span className="visual-caption">Atmospheric diagram · decorative, not a measurement</span>
        </div>
      </header>
      <div className="evidence-notice"><Info size={19} aria-hidden="true"/><p><strong>Know the source.</strong> These are bundled examples, not live measurements or national statistics. There is no observation timestamp; check official local advisories for current decisions.</p><Link to="/about">Method &amp; limits <ArrowUpRight size={14}/></Link></div>
      <section className="atlas-metrics" aria-label="Dataset snapshot">
        <div><span>Example cities</span><strong>{INDIA_CITIES_MOCK.length}<small> cities</small></strong></div>
        <div><span>Mean example AQI</span><strong>{mean}</strong></div>
        <div><span>Example AQI above 200</span><strong>{over200}<small> of {INDIA_CITIES_MOCK.length}</small></strong></div>
        <div><span>Live station monitoring</span><strong className="metric-text">Not verified</strong></div>
      </section>
      <div className="atlas-workspace">
        <section className="atlas-panel" aria-labelledby="comparison-title">
          <div className="panel-heading"><div><p className="eyebrow">01 / CITY INDEX</p><h2 id="comparison-title">Compare example readings</h2></div><span className="panel-meta">{cities.length} / {INDIA_CITIES_MOCK.length}</span></div>
          <div className="table-controls">
            <label className="city-search"><Search size={16} aria-hidden="true"/><span className="sr-only">Search cities</span><input type="search" placeholder="Search cities" value={query} onChange={e=>setQuery(e.target.value)}/></label>
            <label><span className="sr-only">Sort cities</span><select value={order} onChange={e=>setOrder(e.target.value)}><option value="highest">Highest AQI</option><option value="lowest">Lowest AQI</option><option value="name">City A–Z</option></select></label>
          </div>
          <table className="city-table">
            <thead><tr><th scope="col">City</th><th scope="col">AQI / 500</th><th scope="col">Category</th></tr></thead>
            <tbody>{cities.map(city=><tr key={city.name}>
              <th scope="row">{city.name}</th><td><div className="aqi-comparison"><strong>{city.aqi}</strong><div className="aqi-track" aria-hidden="true"><span style={{width:`${city.aqi/5}%`,background:aqiColor(city.aqi)}}/></div></div></td><td><span className="category-label"><i style={{background:aqiColor(city.aqi)}}/>{aqiCategory(city.aqi)}</span></td>
            </tr>)}</tbody>
          </table>
          {!cities.length && <p className="empty-city" role="status">No matching example city. Try a different search.</p>}
          <p className="table-footnote">Source: bundled example values · No verified observation time.</p>
        </section>
        <aside className="atlas-side">
          <section className="atlas-panel">
            <p className="eyebrow">02 / READING GUIDE</p><h2>What the index means</h2>
            <p className="side-description">India-style AQI category bands used by the prototype. Colour is accompanied by a name and range.</p>
            <div className="bands">{bands.map(([label,max],i)=><div key={label}><i style={{background:aqiColor(max)}}/><span>{label}</span><strong>{i===0?0:bands[i-1][1]+1}–{max}</strong></div>)}</div>
          </section>
          <section className="atlas-panel next-steps">
            <p className="eyebrow">03 / GO DEEPER</p><h2>Investigate the signal</h2>
            <Link to="/hcho-map"><Wind size={22}/><div><strong>HCHO layer</strong><span>Explore illustrative pollutant values</span></div><ArrowUpRight size={16}/></Link>
            <Link to="/urban-assistant"><Activity size={22}/><div><strong>Air quality assistant</strong><span>Ask with source-labelled context</span></div><ArrowUpRight size={16}/></Link>
            <Link to="/aqi-map"><Map size={22}/><div><strong>Geographic view</strong><span>Locate the example cities</span></div><ArrowUpRight size={16}/></Link>
          </section>
        </aside>
      </div>
      <footer className="atlas-footer">BharatAQI-X · Research prototype · React / FastAPI / Leaflet <span>Designed for transparent exploration.</span></footer>
    </div>
  );
}

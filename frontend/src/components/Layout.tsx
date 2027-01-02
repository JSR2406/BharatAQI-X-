import { NavLink, Outlet } from "react-router-dom";
import {
  Home, Map, Wind, TrendingUp, Brain, Cpu, Info, Satellite, Activity, MessageCircle
} from "lucide-react";

const navItems = [
  { to: "/", icon: Home, label: "Home" },
  { to: "/aqi-map", icon: Map, label: "AQI Map" },
  { to: "/hcho-map", icon: Wind, label: "HCHO Map" },
  { to: "/forecast", icon: TrendingUp, label: "Forecast" },
  { to: "/explainability", icon: Brain, label: "Explainability" },
  { to: "/ai-analyst", icon: Cpu, label: "AI Analyst" },
  { to: "/urban-assistant", icon: MessageCircle, label: "Air Quality Assistant" },
  { to: "/about", icon: Info, label: "About" },
];

export default function Layout() {
  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="sidebar-brand">
          <div className="brand-mark"><Satellite size={18} color="#fff" /></div>
          <div><div className="gradient-text brand-name">BharatAQI-X</div><div className="brand-caption">Urban air intelligence</div></div>
        </div>
        <nav className="sidebar-nav" aria-label="Main navigation">
          {navItems.map(({ to, icon: Icon, label }) => <NavLink key={to} to={to} end={to === "/"} className={({ isActive }) => `nav-item${isActive ? " active" : ""}`}><Icon size={16} /><span>{label}</span></NavLink>)}
        </nav>
        <div className="sidebar-status"><div className="status-line"><div className="status-dot" /><span>Prototype · no live monitor</span></div><div className="status-source"><Activity size={11} /> Example / dataset readings</div></div>
      </aside>
      <main className="app-main"><Outlet /></main>
    </div>
  );
}

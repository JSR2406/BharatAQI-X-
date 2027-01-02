import { NavLink, Outlet } from "react-router-dom";
import { Home, Map, Wind, TrendingUp, Brain, Cpu, Info, Activity, MessageCircle } from "lucide-react";

const groups = [
  { title: "Explore", items: [
    { to: "/", icon: Home, label: "Overview" },
    { to: "/aqi-map", icon: Map, label: "AQI Map" },
    { to: "/hcho-map", icon: Wind, label: "HCHO Map" },
  ] },
  { title: "Research", items: [
    { to: "/forecast", icon: TrendingUp, label: "Forecast" },
    { to: "/explainability", icon: Brain, label: "Explainability" },
    { to: "/ai-analyst", icon: Cpu, label: "AI Analyst" },
    { to: "/urban-assistant", icon: MessageCircle, label: "Air Quality Assistant" },
  ] },
  { title: "Project", items: [{ to: "/about", icon: Info, label: "About" }] },
];

export default function Layout() {
  return (
    <div className="app-shell">
      <a className="skip-link" href="#main-content">Skip to content</a>
      <aside className="sidebar">
        <NavLink to="/" className="sidebar-brand" aria-label="BharatAQI-X home">
          <img src="/favicon.svg" className="brand-mark" width="42" height="42" alt="" />
          <div><div className="brand-name">BharatAQI-X</div><div className="brand-caption">AIR INTELLIGENCE LAB</div></div>
        </NavLink>
        <nav className="sidebar-nav" aria-label="Main navigation">
          {groups.map(group => <div className="nav-group" key={group.title}>
            <div className="nav-label">{group.title}</div>
            {group.items.map(({to, icon: Icon, label}) => <NavLink key={to} to={to} end={to === "/"} className={({ isActive }) => `nav-item${isActive ? " active" : ""}`}><Icon size={17} aria-hidden="true" /><span>{label}</span></NavLink>)}
          </div>)}
        </nav>
        <div className="sidebar-status"><div className="status-line"><div className="status-dot" /><span>Research prototype</span></div><div className="status-source"><Activity size={12} /> No verified live monitor</div></div>
      </aside>
      <main className="app-main" id="main-content" tabIndex={-1}><Outlet /></main>
    </div>
  );
}

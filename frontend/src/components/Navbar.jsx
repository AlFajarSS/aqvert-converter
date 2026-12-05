import { useEffect, useRef } from "react";
import { useApp } from "../App.jsx";
import { FEATURES } from "../features.js";

export default function Navbar({ route }) {
  const { t, key, lang, setLang, theme, setTheme } = useApp();
  const menu = useRef(null);
  useEffect(() => {
    const close = (e) => { if (menu.current && !menu.current.contains(e.target)) menu.current.removeAttribute("open"); };
    document.addEventListener("click", close);
    return () => document.removeEventListener("click", close);
  }, []);
  const link = (href, label) => (
    <a key={href} href={`#${href}`} className={route === href ? "active" : ""}>{label}</a>
  );
  return (
    <header className="nav">
      <a className="logo" href="#/">AQ<span>vert</span></a>
      <nav className="links">
        {link("/", t("home"))}
        <details className="menu" ref={menu}>
          <summary className={route.startsWith("/convert/") ? "active" : ""}>{t("features")} ▾</summary>
          <div className="menu-list" onClick={() => menu.current?.removeAttribute("open")}>
            {FEATURES.filter((f) => f.enabled).map((f) => link(`/convert/${f.id}`, t(`f_${key(f.id)}`)))}
          </div>
        </details>
        {link("/report", t("report"))}
      </nav>
      <div className="tools">
        <button className="chip" onClick={() => setLang(lang === "id" ? "en" : "id")} aria-label="Language">
          {lang === "id" ? "ID" : "EN"}
        </button>
        <button className="chip" onClick={() => setTheme(theme === "dark" ? "light" : "dark")} aria-label="Theme">
          {theme === "dark" ? "☀️" : "🌙"}
        </button>
      </div>
    </header>
  );
}

import { useEffect, useRef, useState } from "react";
import { useApp } from "../App.jsx";
import { CATEGORIES, FEATURES } from "../features.js";

// Fitur aktif dikelompokkan per kategori (kategori kosong tidak tampil)
const GROUPS = CATEGORIES
  .map((c) => ({ c, list: FEATURES.filter((f) => f.enabled && f.category === c) }))
  .filter((g) => g.list.length);

export default function Navbar({ route }) {
  const { t, key, lang, setLang, theme, setTheme, openStart } = useApp();
  const [mega, setMega] = useState(false);     // panel "Fitur" (desktop)
  const [mobile, setMobile] = useState(false); // menu di HP
  const wrap = useRef(null);

  // tutup menu saat pindah halaman, klik di luar, atau tekan Esc
  useEffect(() => { setMega(false); setMobile(false); }, [route]);
  useEffect(() => {
    const onDown = (e) => { if (wrap.current && !wrap.current.contains(e.target)) { setMega(false); setMobile(false); } };
    const onKey = (e) => { if (e.key === "Escape") { setMega(false); setMobile(false); } };
    document.addEventListener("mousedown", onDown);
    document.addEventListener("keydown", onKey);
    return () => {
      document.removeEventListener("mousedown", onDown);
      document.removeEventListener("keydown", onKey);
    };
  }, []);

  const groups = GROUPS.map(({ c, list }) => (
    <div className="mega-col" key={c}>
      <div className="mega-title">{t(`cat_${key(c)}`)}</div>
      {list.map((f) => (
        <a key={f.id} href={`#/convert/${f.id}`} className={route === `/convert/${f.id}` ? "active" : ""}>
          <span className="mi">{f.icon}</span>
          <span className="mt">{t(`f_${key(f.id)}`)}</span>
          <em>{f.label}</em>
        </a>
      ))}
    </div>
  ));

  return (
    <header className="nav" ref={wrap}>
      <div className="nav-inner">
        <a className="logo" href="#/" aria-label="AQvert">AQ<span>vert</span></a>

        <nav className="links" aria-label="Main">
          <a href="#/" className={route === "/" ? "active" : ""}>{t("home")}</a>
          <button className={`navbtn ${mega || route.startsWith("/convert/") ? "active" : ""}`}
                  aria-haspopup="true" aria-expanded={mega} onClick={() => setMega(!mega)}>
            {t("features")} <span className="caret">▾</span>
          </button>
          <a href="#/report" className={route === "/report" ? "active" : ""}>{t("report")}</a>
        </nav>

        <div className="tools">
          <button className="chip" onClick={() => setLang(lang === "id" ? "en" : "id")} aria-label="Language">
            {lang === "id" ? "ID" : "EN"}
          </button>
          <button className="chip" onClick={() => setTheme(theme === "dark" ? "light" : "dark")} aria-label="Theme">
            {theme === "dark" ? "☀️" : "🌙"}
          </button>
          <button className="btn primary sm cta" onClick={openStart}>{t("start")} ↗</button>
          <button className="chip burger" aria-label="Menu" aria-expanded={mobile} onClick={() => setMobile(!mobile)}>
            {mobile ? "✕" : "☰"}
          </button>
        </div>
      </div>

      {mega && <div className="mega">{groups}</div>}

      {mobile && (
        <div className="mpanel">
          {groups}
          <a className="mlink" href="#/report">{t("report")}</a>
          <button className="btn primary" onClick={() => { setMobile(false); openStart(); }}>{t("start")} ↗</button>
        </div>
      )}
    </header>
  );
}

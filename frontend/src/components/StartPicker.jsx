import { useEffect, useRef, useState } from "react";
import { useApp } from "../App.jsx";
import { CATEGORIES, FEATURES } from "../features.js";

// Jendela "Mau convert apa?" — muncul saat tombol Mulai convert ditekan
export default function StartPicker({ open, onClose }) {
  const { t, key } = useApp();
  const [q, setQ] = useState("");
  const [cat, setCat] = useState("all");
  const input = useRef(null);

  useEffect(() => {
    if (!open) return undefined;
    setQ("");
    setCat("all");
    input.current?.focus();
    const onKey = (e) => { if (e.key === "Escape") onClose(); };
    document.addEventListener("keydown", onKey);
    const before = document.body.style.overflow;
    document.body.style.overflow = "hidden";           // halaman di belakang tidak ikut bergulir
    return () => {
      document.removeEventListener("keydown", onKey);
      document.body.style.overflow = before;
    };
  }, [open]);

  if (!open) return null;

  const cats = CATEGORIES.filter((c) => FEATURES.some((f) => f.enabled && f.category === c));
  const s = q.trim().toLowerCase();
  const items = FEATURES.filter((f) =>
    f.enabled && (cat === "all" || f.category === cat) &&
    (!s || [f.id, f.label, t(`f_${key(f.id)}`), ...f.accept, ...f.targets].join(" ").toLowerCase().includes(s)));

  return (
    <div className="overlay" onMouseDown={(e) => { if (e.target === e.currentTarget) onClose(); }}>
      <div className="modal" role="dialog" aria-modal="true" aria-labelledby="pick-title">
        <div className="modal-head">
          <div>
            <h2 id="pick-title">{t("pickTitle")}</h2>
            <p className="muted">{t("pickSub")}</p>
          </div>
          <button className="chip" onClick={onClose} aria-label={t("close")}>✕</button>
        </div>

        <input ref={input} className="search" type="search" value={q} placeholder={t("searchPh")}
               onChange={(e) => setQ(e.target.value)} />

        <div className="chips">
          <button className={`pill ${cat === "all" ? "on" : ""}`} onClick={() => setCat("all")}>{t("all")}</button>
          {cats.map((c) => (
            <button key={c} className={`pill ${cat === c ? "on" : ""}`} onClick={() => setCat(c)}>{t(`cat_${key(c)}`)}</button>
          ))}
        </div>

        <div className="pick-grid">
          {items.map((f) => (
            <a key={f.id} href={`#/convert/${f.id}`} className="pick" onClick={onClose}>
              <span className="mi">{f.icon}</span>
              <span className="pick-text"><b>{t(`f_${key(f.id)}`)}</b><small>{f.label}</small></span>
            </a>
          ))}
          {items.length === 0 && <p className="muted">{t("noResult")}</p>}
        </div>
      </div>
    </div>
  );
}

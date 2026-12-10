import { useEffect, useState } from "react";
import { useApp } from "../App.jsx";
import { CATEGORIES, FEATURES } from "../features.js";
import { FILE_TTL_MIN } from "../config.js";

// Semua angka di beranda dihitung dari features.js, jadi selalu sesuai fitur yang aktif
const ON = FEATURES.filter((f) => f.enabled);
const NORM = { jpeg: "jpg", tif: "tiff", heif: "heic" };
const FORMAT_COUNT = new Set(ON.flatMap((f) => [...f.accept, ...f.targets]).map((e) => NORM[e] || e)).size;
const MAX_MB = Math.max(...ON.map((f) => f.maxMB));
const MAX_TEXT = MAX_MB >= 1024 ? `${MAX_MB / 1024} GB` : `${MAX_MB} MB`;
const LABELS = [...new Set(ON.map((f) => f.label))];
const CHIPS = ["PNG → SVG", "MP4 → MP3", "WEBP → JPG", "GIF → MP4", "HEIC → JPG", "MOV → MP4"].filter((l) => LABELS.includes(l));
const WORDS = CHIPS.length ? CHIPS : LABELS.slice(0, 5);
const CATS = CATEGORIES.filter((c) => ON.some((f) => f.category === c));

export default function Home() {
  const { t, key, openStart } = useApp();
  const [i, setI] = useState(0);
  const [cat, setCat] = useState("all");

  useEffect(() => {
    const id = setInterval(() => setI((n) => (n + 1) % WORDS.length), 2400);
    return () => clearInterval(id);
  }, []);

  const list = ON.filter((f) => cat === "all" || f.category === cat);
  const toTools = (e) => { e.preventDefault(); document.getElementById("tools")?.scrollIntoView({ behavior: "smooth" }); };

  return (
    <>
      {/* ===== hero ===== */}
      <section className="hero">
        <span className="eyebrow">✦ {t("badge")}</span>
        <h1>
          <span className="l1">{t("heroTitle")}</span>
          <span key={i} className="grad swap">{WORDS[i]}.</span>
        </h1>
        <p className="sub">{t("heroSub")}</p>
        <div className="hero-cta">
          <button className="btn primary" onClick={openStart}>{t("start")} ↗</button>
          <a className="btn" href="#tools" onClick={toTools}>{t("seeTools")}</a>
        </div>

        <div className="stage" aria-hidden="true">
          <div className="hstat l"><b>{ON.length}</b><span>{t("statTools")}</span></div>
          <div className="orb-wrap">
            <div className="orb" />
            <div className="orb-core"><span className="grad">AQ</span></div>
          </div>
          {CHIPS.map((c, n) => <span key={c} className={`fchip c${n}`}>{c}</span>)}
          <div className="hstat r"><b>{FORMAT_COUNT}</b><span>{t("statFormats")}</span></div>
        </div>
      </section>

      {/* ===== pita berjalan ===== */}
      <div className="ribbon-wrap" aria-hidden="true">
        <div className="ribbon">
          <div className="ribbon-track">
            {[0, 1].map((k) => (
              <div className="ribbon-set" key={k}>
                {LABELS.map((l) => <span key={l}>{l}<i>✦</i></span>)}
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* ===== daftar fitur ===== */}
      <div className="section-head" id="tools">
        <h2>{t("toolsTitle")}</h2>
        <div className="chips">
          <button className={`pill ${cat === "all" ? "on" : ""}`} onClick={() => setCat("all")}>{t("all")}</button>
          {CATS.map((c) => (
            <button key={c} className={`pill ${cat === c ? "on" : ""}`} onClick={() => setCat(c)}>{t(`cat_${key(c)}`)}</button>
          ))}
        </div>
      </div>
      <section className="grid">
        {list.map((f) => (
          <a key={f.id} href={`#/convert/${f.id}`} className="card">
            <div className="cardtop"><span className="icon">{f.icon}</span><span className="tag">{f.label}</span></div>
            <h3>{t(`f_${key(f.id)}`)}</h3>
            <p>{t(`d_${key(f.id)}`)}</p>
            <span className="go">{t("open")} →</span>
          </a>
        ))}
      </section>

      {/* ===== angka ===== */}
      <section className="stats">
        <div className="stat"><b>{ON.length}</b><span>{t("statTools")}</span></div>
        <div className="stat"><b>{FORMAT_COUNT}</b><span>{t("statFormats")}</span></div>
        <div className="stat"><b>{MAX_TEXT}</b><span>{t("statMax")}</span></div>
        <div className="stat"><b>{FILE_TTL_MIN} {t("minShort")}</b><span>{t("statDelete")}</span></div>
      </section>

      {/* ===== kenapa AQvert ===== */}
      <h2 className="center-h">{t("whyTitle")}</h2>
      <section className="why">
        <div className="why-card"><span className="icon">🔒</span><h3>{t("why1t")}</h3><p>{t("why1d").replace("{n}", FILE_TTL_MIN)}</p></div>
        <div className="why-card"><span className="icon">⚡</span><h3>{t("why2t")}</h3><p>{t("why2d")}</p></div>
        <div className="why-card"><span className="icon">🧩</span><h3>{t("why3t")}</h3><p>{t("why3d")}</p></div>
      </section>

      {/* ===== ajakan terakhir ===== */}
      <section className="cta-band">
        <h2>{t("ctaTitle")}</h2>
        <p>{t("ctaSub")}</p>
        <button className="btn primary" onClick={openStart}>{t("start")} ↗</button>
      </section>
    </>
  );
}

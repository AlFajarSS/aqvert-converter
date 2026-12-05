import { useEffect, useState } from "react";
import { useApp } from "../App.jsx";
import { FEATURES } from "../features.js";

const WORDS = ["PNG → SVG", "WEBP → JPG", "WEBP → PNG", "JFIF → PNG", "HEIC → JPG", "SVG → PNG"];

export default function Home() {
  const { t, key } = useApp();
  const [i, setI] = useState(0);
  useEffect(() => {
    const id = setInterval(() => setI((n) => (n + 1) % WORDS.length), 2200);
    return () => clearInterval(id);
  }, []);
  return (
    <>
      <section className="hero">
        <h1>{t("heroTitle")}<br /><span key={i} className="swap">{WORDS[i]}</span></h1>
        <p>{t("heroSub")}</p>
        <a className="btn primary" href="#/convert/image-converter">{t("start")}</a>
      </section>
      <h2 className="section">{t("features")}</h2>
      <section className="grid">
        {FEATURES.map((f) => (
          <article key={f.id} className={`card ${f.enabled ? "" : "off"}`}>
            <div className="cardtop"><span className="icon">{f.icon}</span><span className="tag">{f.label}</span></div>
            <h3>{t(`f_${key(f.id)}`)}</h3>
            <p>{t(`d_${key(f.id)}`)}</p>
            {f.enabled
              ? <a className="btn" href={`#/convert/${f.id}`}>{t("open")} →</a>
              : <span className="badge">{t("soon")}</span>}
          </article>
        ))}
      </section>
    </>
  );
}

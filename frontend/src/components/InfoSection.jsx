import { useApp } from "../App.jsx";
import { INFO } from "../info.js";

export default function InfoSection({ feature }) {
  const { t, lang } = useApp();
  const info = INFO[feature.id]?.[lang];
  if (!info) return null;
  return (
    <section className="info">
      <h2>{info.title}</h2>
      <p>{info.what}</p>
      <div className="info-grid">
        <div>
          <h3>{t("whyHeading")}</h3>
          <ul>{info.why.map((w) => <li key={w}>{w}</li>)}</ul>
        </div>
        <div>
          <h3>{t("howHeading")}</h3>
          <ol>{[t("how1"), t("how2"), t("how3")].map((s) => <li key={s}>{s}</li>)}</ol>
        </div>
      </div>
      <p className="infonote">💡 {info.note}</p>
    </section>
  );
}

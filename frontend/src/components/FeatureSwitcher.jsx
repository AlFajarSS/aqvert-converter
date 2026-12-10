import { useApp } from "../App.jsx";
import { FEATURES } from "../features.js";

// Baris pil "Convert lainnya" di atas tiap halaman convert:
// fitur dalam kategori yang sama + tombol untuk membuka semua fitur.
export default function FeatureSwitcher({ current }) {
  const { t, key, openStart } = useApp();
  const same = FEATURES.filter((f) => f.enabled && f.category === current.category);
  return (
    <div className="switcher">
      <span className="switch-label">{t("switchTitle")}</span>
      <div className="switch-list">
        {same.map((f) => (
          <a key={f.id} href={`#/convert/${f.id}`} className={`pill ${f.id === current.id ? "on" : ""}`}
             aria-current={f.id === current.id ? "page" : undefined}>
            {t(`f_${key(f.id)}`)}
          </a>
        ))}
        <button className="pill ghost" onClick={openStart}>{t("moreTools")} ＋</button>
      </div>
    </div>
  );
}

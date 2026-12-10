import { useRef, useState } from "react";
import { useApp } from "../App.jsx";
import { API } from "../config.js";
import InfoSection from "../components/InfoSection.jsx";
import FeatureSwitcher from "../components/FeatureSwitcher.jsx";

let uid = 0;
const extOf = (n) => (n.split(".").pop() || "").toLowerCase();
const fmtSize = (b) => (b >= 1048576 ? `${(b / 1048576).toFixed(1)} MB` : `${Math.max(1, Math.round(b / 1024))} KB`);

export default function Converter({ feature }) {
  const { t, key } = useApp();
  const [items, setItems] = useState([]);
  const [target, setTarget] = useState(feature.targets[0]);
  const [opts, setOpts] = useState(() => Object.fromEntries((feature.options || []).map((o) => [o.name, o.default])));
  const [drag, setDrag] = useState(false);
  const [busy, setBusy] = useState(false);
  const input = useRef(null);

  const patch = (id, p) => setItems((list) => list.map((x) => (x.id === id ? { ...x, ...p } : x)));

  function addFiles(fileList) {
    const added = Array.from(fileList).map((file) => {
      let error = null;
      if (!feature.accept.includes(extOf(file.name))) error = "err_bad_extension";
      else if (file.size === 0) error = "err_empty_file";
      else if (file.size > feature.maxMB * 1024 * 1024) error = "err_file_too_large";
      return { id: ++uid, file, status: error ? "error" : "idle", error, result: null };
    });
    setItems((list) => [...list, ...added]);
  }

  async function convertOne(item) {
    patch(item.id, { status: "loading", error: null });
    const body = new FormData();
    body.append("file", item.file);
    body.append("target", target);
    if (feature.options?.length) body.append("options", JSON.stringify(opts));
    try {
      const res = await fetch(`${API}/api/convert/${feature.id}`, { method: "POST", body });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) {
        const code = data?.detail?.code;
        return patch(item.id, { status: "error", error: code ? `err_${code}` : "err_unknown" });
      }
      patch(item.id, { status: "done", result: data });
    } catch {
      patch(item.id, { status: "error", error: "err_network" });
    }
  }

  async function convertAll() {
    setBusy(true);
    for (const item of items.filter((x) => x.status === "idle")) await convertOne(item);
    setBusy(false);
  }

  const pending = items.some((x) => x.status === "idle");
  const onDrop = (e) => { e.preventDefault(); setDrag(false); if (e.dataTransfer.files.length) addFiles(e.dataTransfer.files); };

  return (
    <section className="converter">
      <a className="back" href="#/">{t("back")}</a>
      <div className="titlerow"><h1>{t(`f_${key(feature.id)}`)}</h1><span className="tag">{feature.label}</span></div>
      <p className="muted">{t(`d_${key(feature.id)}`)}</p>

      <div className={`drop ${drag ? "drag" : ""}`}
           onDragOver={(e) => { e.preventDefault(); setDrag(true); }}
           onDragLeave={() => setDrag(false)} onDrop={onDrop}>
        <div className="big">📂</div>
        <strong>{t("drop")}</strong>
        <span className="muted">{t("or")}</span>
        <button className="btn" onClick={() => input.current?.click()}>{t("choose")}</button>
        <input ref={input} type="file" multiple hidden accept={feature.accept.map((e) => `.${e}`).join(",")}
               onChange={(e) => { addFiles(e.target.files); e.target.value = ""; }} />
        <small className="muted">{t("allowed")}: {feature.accept.join(", ").toUpperCase()} · {t("maxSize")} {feature.maxMB >= 1024 ? `${feature.maxMB / 1024} GB` : `${feature.maxMB} MB`}</small>
      </div>

      {feature.targets.length > 1 && (
        <div className="row">
          <label>{t("outputFormat")}</label>
          <select value={target} onChange={(e) => setTarget(e.target.value)} disabled={busy}>
            {feature.targets.map((x) => <option key={x} value={x}>{x.toUpperCase()}</option>)}
          </select>
        </div>
      )}

      {feature.options?.length > 0 && (
        <div className="row">
          {feature.options.map((o) => (
            <label key={o.name} className="opt">
              {t(`opt_${o.name}`)}
              <select value={opts[o.name]} disabled={busy}
                      onChange={(e) => setOpts({ ...opts, [o.name]: Number(e.target.value) })}>
                {o.choices.map((c) => <option key={c} value={c}>{c} {t(`unit_${o.unit}`)}</option>)}
              </select>
            </label>
          ))}
        </div>
      )}

      {items.length > 0 && (
        <>
          <ul className="files">
            {items.map((it) => (
              <li key={it.id}>
                <div className="fname"><b>{it.file.name}</b><small className="muted">{fmtSize(it.file.size)}</small></div>
                <div className="state">
                  {it.status === "idle" && <span className="muted">{t("waiting")}</span>}
                  {it.status === "loading" && <span className="loading"><i className="spin" />{t("converting")}</span>}
                  {it.status === "error" && <span className="bad">{t(it.error)}</span>}
                  {it.status === "done" && (
                    <a className="btn primary sm" href={`${API}/api/download/${it.result.download_id}`}
                       onClick={() => setTimeout(() => patch(it.id, { status: "saved" }), 500)}>
                      ⬇ {t("download")}
                    </a>
                  )}
                  {it.status === "saved" && <span className="ok">✓ {t("downloaded")}</span>}
                </div>
              </li>
            ))}
          </ul>
          <div className="row">
            <button className="btn primary" disabled={busy || !pending} onClick={convertAll}>
              {busy ? t("converting") : t("convert")}
            </button>
            <button className="btn" disabled={busy} onClick={() => setItems([])}>{t("clear")}</button>
          </div>
        </>
      )}
      <p className="muted note">🔒 {t("privacy")}</p>
      <FeatureSwitcher current={feature} />
      <InfoSection feature={feature} />
    </section>
  );
}

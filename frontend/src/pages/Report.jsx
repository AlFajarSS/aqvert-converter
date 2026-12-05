import { useState } from "react";
import { useApp } from "../App.jsx";
import { API, REPO_URL } from "../config.js";

export default function Report() {
  const { t } = useApp();
  const [f, setF] = useState({ category: "bug", title: "", message: "", contact: "" });
  const [state, setState] = useState({ status: "idle", error: "" });
  const set = (k) => (e) => setF({ ...f, [k]: e.target.value });

  async function submit(e) {
    e.preventDefault();
    setState({ status: "loading", error: "" });
    try {
      const res = await fetch(`${API}/api/bug-report`, {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ ...f, contact: f.contact || null }),
      });
      if (!res.ok) {
        const d = await res.json().catch(() => ({}));
        const code = d?.detail?.code;
        return setState({ status: "error", error: code ? `err_${code}` : "err_unknown" });
      }
      setF({ category: "bug", title: "", message: "", contact: "" });
      setState({ status: "ok", error: "" });
    } catch {
      setState({ status: "error", error: "err_network" });
    }
  }

  return (
    <section className="converter">
      <h1>{t("reportTitle")}</h1>
      <form className="form" onSubmit={submit}>
        <label>{t("category")}
          <select value={f.category} onChange={set("category")}>
            <option value="bug">{t("cBug")}</option><option value="error">{t("cError")}</option>
            <option value="feature">{t("cFeature")}</option><option value="other">{t("cOther")}</option>
          </select>
        </label>
        <label>{t("title")}<input value={f.title} onChange={set("title")} minLength={3} maxLength={120} required /></label>
        <label>{t("message")}<textarea rows={6} value={f.message} onChange={set("message")} minLength={10} maxLength={2000} required /></label>
        <label>{t("contact")}<input value={f.contact} onChange={set("contact")} maxLength={200} /></label>
        <button className="btn primary" disabled={state.status === "loading"}>{t("send")}</button>
        {state.status === "ok" && <p className="ok">✓ {t("sent")}</p>}
        {state.status === "error" && <p className="bad">{t(state.error)}</p>}
      </form>
      <p className="muted note"><a href={`${REPO_URL}/issues`} target="_blank" rel="noopener noreferrer">{t("github")} →</a></p>
    </section>
  );
}

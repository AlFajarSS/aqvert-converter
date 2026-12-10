import { createContext, useContext, useEffect, useState } from "react";
import { T } from "./i18n.js";
import { FEATURES } from "./features.js";
import Navbar from "./components/Navbar.jsx";
import StartPicker from "./components/StartPicker.jsx";
import Home from "./pages/Home.jsx";
import Converter from "./pages/Converter.jsx";
import Report from "./pages/Report.jsx";

const Ctx = createContext(null);
export const useApp = () => useContext(Ctx);

const read = (k, d) => { try { return localStorage.getItem(k) || d; } catch { return d; } };
const write = (k, v) => { try { localStorage.setItem(k, v); } catch { /* abaikan */ } };

function useRoute() {
  const get = () => location.hash.replace(/^#/, "") || "/";
  const [route, setRoute] = useState(get);
  useEffect(() => {
    const on = () => { setRoute(get()); window.scrollTo(0, 0); };
    window.addEventListener("hashchange", on);
    return () => window.removeEventListener("hashchange", on);
  }, []);
  return route;
}

export default function App() {
  const [lang, setLang] = useState(() => read("aq-lang", navigator.language?.startsWith("id") ? "id" : "en"));
  const [theme, setTheme] = useState(() => read("aq-theme", "dark"));
  const route = useRoute();
  const [picker, setPicker] = useState(false);   // jendela "Mau convert apa?"
  useEffect(() => { setPicker(false); }, [route]);

  useEffect(() => { document.documentElement.dataset.theme = theme; write("aq-theme", theme); }, [theme]);
  useEffect(() => { document.documentElement.lang = lang; write("aq-lang", lang); }, [lang]);

  const t = (k) => T[lang][k] ?? T.id[k] ?? k;
  const key = (id) => id.replace(/-/g, "_");
  const feature = FEATURES.find((f) => route === `/convert/${f.id}` && f.enabled);

  let page = <Home />;
  if (route === "/report") page = <Report />;
  else if (route.startsWith("/convert/")) page = feature ? <Converter key={feature.id} feature={feature} /> : <Home />;

  return (
    <Ctx.Provider value={{ lang, setLang, theme, setTheme, t, key, openStart: () => setPicker(true) }}>
      <div className="blob b1" /><div className="blob b2" />
      <Navbar route={route} />
      <main className="container">{page}</main>
      <footer className="footer">{t("madeWith")}</footer>
      <StartPicker open={picker} onClose={() => setPicker(false)} />
    </Ctx.Provider>
  );
}

// Menyetel tema SEBELUM halaman tergambar, supaya tidak ada kedipan gelap/terang.
// Dibuat sebagai file terpisah (bukan inline) karena aturan keamanan CSP melarang script inline.
(function () {
  var theme = "dark";
  try {
    var saved = localStorage.getItem("aq-theme");
    if (saved === "light" || saved === "dark") theme = saved;
  } catch (e) { /* abaikan */ }
  document.documentElement.setAttribute("data-theme", theme);
})();

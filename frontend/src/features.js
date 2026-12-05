/* DAFTAR FITUR. Untuk mengaktifkan fitur baru: ubah enabled menjadi true
   (pastikan converter-nya sudah didaftarkan di backend/converters/__init__.py
   dan penjelasannya sudah diisi di info.js). */
export const FEATURES = [
  { id: "image-converter", icon: "🖼️", enabled: true, label: "IMG → IMG",
    accept: ["png", "jpg", "jpeg", "jfif", "webp", "bmp", "gif", "tif", "tiff"],
    targets: ["png", "jpg", "webp", "bmp", "gif", "tiff"] },
  { id: "png-to-svg", icon: "✨", enabled: true, label: "PNG → SVG", accept: ["png"], targets: ["svg"] },
  { id: "webp-to-jpg", icon: "🌄", enabled: true, label: "WEBP → JPG", accept: ["webp"], targets: ["jpg"] },
  { id: "webp-to-png", icon: "🧩", enabled: true, label: "WEBP → PNG", accept: ["webp"], targets: ["png"] },
  { id: "jfif-to-png", icon: "📷", enabled: true, label: "JFIF → PNG", accept: ["jfif"], targets: ["png"] },
  { id: "heic-to-jpg", icon: "📱", enabled: true, label: "HEIC → JPG", accept: ["heic", "heif"], targets: ["jpg"] },
  { id: "heic-to-png", icon: "🍎", enabled: true, label: "HEIC → PNG", accept: ["heic", "heif"], targets: ["png"] },
  { id: "svg-converter", icon: "🎨", enabled: true, label: "SVG → IMG", accept: ["svg"], targets: ["png", "jpg", "webp"] },
];

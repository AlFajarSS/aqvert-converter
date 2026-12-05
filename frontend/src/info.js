/* Penjelasan ("Pengertian") yang tampil di bawah tiap fitur.
   Saat mengaktifkan fitur baru, tambahkan entri dengan id yang sama di sini. */
export const INFO = {
  "webp-to-png": {
    id: {
      title: "Apa itu WEBP dan PNG?",
      what: "WEBP adalah format gambar modern buatan Google yang ukurannya kecil, mendukung transparansi dan animasi. PNG adalah format gambar tanpa kehilangan kualitas (lossless) yang didukung hampir semua aplikasi dan situs.",
      why: ["Aplikasi editor atau situs tertentu belum bisa membuka file WEBP", "Kamu butuh gambar dengan latar transparan yang kompatibel di mana saja", "Kamu ingin mengedit gambar berulang kali tanpa kualitas turun"],
      note: "Konversi tidak mengembalikan kualitas WEBP yang sudah terkompresi, dan ukuran file PNG biasanya lebih besar. Jika WEBP beranimasi, hanya frame pertama yang dipakai.",
    },
    en: {
      title: "What are WEBP and PNG?",
      what: "WEBP is a modern image format by Google that is small and supports transparency and animation. PNG is a lossless image format supported by almost every app and website.",
      why: ["Some editors or websites can't open WEBP files", "You need a transparent-background image that works everywhere", "You want to edit an image repeatedly without losing quality"],
      note: "Converting does not restore quality already lost in a compressed WEBP, and PNG files are usually larger. For animated WEBP, only the first frame is used.",
    },
  },
  "jfif-to-png": {
    id: {
      title: "Apa itu JFIF dan PNG?",
      what: "JFIF (JPEG File Interchange Format) pada dasarnya adalah gambar JPEG dengan ekstensi .jfif, sering muncul saat gambar disimpan dari browser. PNG adalah format lossless yang didukung luas.",
      why: ["Situs atau aplikasi menolak file berekstensi .jfif", "Kamu ingin format yang lebih umum dan mudah dibagikan", "Kamu akan mengedit gambar dan tidak ingin kompresi JPEG bertambah"],
      note: "JPEG tidak punya transparansi, jadi hasil PNG tetap tanpa latar transparan. Ukuran file PNG biasanya lebih besar dari JFIF.",
    },
    en: {
      title: "What are JFIF and PNG?",
      what: "JFIF (JPEG File Interchange Format) is essentially a JPEG image with a .jfif extension, often seen when saving images from a browser. PNG is a widely supported lossless format.",
      why: ["A website or app rejects .jfif files", "You want a more common, easily shared format", "You will edit the image and don't want more JPEG compression"],
      note: "JPEG has no transparency, so the PNG result has no transparent background either. PNG files are usually larger than JFIF.",
    },
  },
  "webp-to-jpg": {
    id: {
      title: "Apa itu WEBP dan JPG?",
      what: "WEBP adalah format gambar modern yang ringan. JPG adalah format foto paling umum yang bisa dibuka di hampir semua perangkat dan situs.",
      why: ["Situs atau aplikasi tidak menerima WEBP", "Kamu mengirim foto ke orang lain dan ingin format yang pasti terbuka", "Kamu ingin ukuran file yang kecil untuk foto"],
      note: "JPG tidak mendukung transparansi, jadi area transparan akan menjadi putih.",
    },
    en: {
      title: "What are WEBP and JPG?",
      what: "WEBP is a lightweight modern image format. JPG is the most common photo format and opens on almost every device and website.",
      why: ["A website or app doesn't accept WEBP", "You are sending photos and want a format that always opens", "You want small file sizes for photos"],
      note: "JPG does not support transparency, so transparent areas become white.",
    },
  },
  "png-to-svg": {
    id: {
      title: "Apa itu PNG dan SVG?",
      what: "PNG adalah gambar berbasis piksel. SVG adalah gambar vektor berbasis bentuk dan garis sehingga bisa diperbesar tanpa pecah, cocok untuk logo dan ikon.",
      why: ["Membutuhkan logo atau ikon yang tajam di ukuran berapa pun", "Ingin mengedit bentuk di aplikasi desain vektor", "Dipakai di website agar tampil tajam di layar beresolusi tinggi"],
      note: "Hasil terbaik didapat dari gambar sederhana dengan warna tegas. Foto yang detail tidak cocok diubah menjadi SVG.",
    },
    en: {
      title: "What are PNG and SVG?",
      what: "PNG is a pixel-based image. SVG is a vector image made of shapes and lines, so it scales without losing sharpness, which suits logos and icons.",
      why: ["You need a logo or icon that stays sharp at any size", "You want to edit shapes in a vector design app", "You use it on a website so it looks sharp on high-resolution screens"],
      note: "Best results come from simple images with solid colors. Detailed photos are not suited for SVG.",
    },
  },
  "image-converter": {
    id: {
      title: "Tentang Image Converter",
      what: "Alat serbaguna untuk mengubah gambar antar format populer: PNG, JPG, WEBP, BMP, GIF, dan TIFF. Pilih format hasil, lalu convert.",
      why: ["Menyesuaikan format dengan syarat upload sebuah situs", "Memperkecil ukuran file (misalnya ke WEBP atau JPG)", "Mendapat format yang kompatibel dengan aplikasi tertentu"],
      note: "Memilih JPG atau BMP membuat area transparan menjadi putih karena format itu tidak mendukung transparansi.",
    },
    en: {
      title: "About Image Converter",
      what: "An all-purpose tool for converting images between popular formats: PNG, JPG, WEBP, BMP, GIF and TIFF. Pick the output format, then convert.",
      why: ["Match the format a website requires for uploads", "Reduce file size (for example to WEBP or JPG)", "Get a format compatible with a specific app"],
      note: "Choosing JPG or BMP turns transparent areas white because those formats don't support transparency.",
    },
  },
  "heic-to-jpg": {
    id: {
      title: "Apa itu HEIC dan JPG?",
      what: "HEIC adalah format foto bawaan iPhone dan iPad. Ukurannya sekitar separuh JPG dengan kualitas serupa, tetapi belum bisa dibuka di banyak aplikasi, situs, dan perangkat lama. JPG adalah format foto yang bisa dibuka di mana saja.",
      why: ["Foto iPhone tidak bisa dibuka atau diunggah di Windows atau sebuah situs", "Ingin mengirim foto ke orang lain tanpa masalah kompatibilitas", "Perlu format yang diterima semua aplikasi editing"],
      note: "Hasil JPG hanya berisi gambar. Metadata seperti lokasi tidak ikut disalin. Foto berformat Live Photo diambil sebagai gambar diam saja.",
    },
    en: {
      title: "What are HEIC and JPG?",
      what: "HEIC is the default photo format on iPhone and iPad. It is about half the size of JPG at similar quality, but many apps, websites and older devices can't open it. JPG opens everywhere.",
      why: ["iPhone photos won't open or upload on Windows or a website", "You want to share photos without compatibility problems", "You need a format every editing app accepts"],
      note: "The JPG result contains the image only. Metadata such as location is not copied. Live Photos are converted as still images.",
    },
  },
  "heic-to-png": {
    id: {
      title: "Apa itu HEIC dan PNG?",
      what: "HEIC adalah format foto bawaan iPhone dan iPad yang hemat ruang. PNG adalah format lossless yang menjaga detail gambar dan didukung luas.",
      why: ["Ingin menyimpan foto tanpa kompresi tambahan untuk diedit", "Aplikasi atau situs tidak mendukung HEIC", "Butuh format yang stabil untuk dokumen atau desain"],
      note: "File PNG dari foto biasanya jauh lebih besar daripada HEIC atau JPG. Jika hanya ingin dibagikan, HEIC ke JPG lebih hemat ruang.",
    },
    en: {
      title: "What are HEIC and PNG?",
      what: "HEIC is the space-saving default photo format on iPhone and iPad. PNG is a lossless format that preserves detail and is widely supported.",
      why: ["You want to keep the photo without extra compression for editing", "An app or website doesn't support HEIC", "You need a stable format for documents or designs"],
      note: "PNG files from photos are usually much larger than HEIC or JPG. If you only want to share, HEIC to JPG saves more space.",
    },
  },
  "svg-converter": {
    id: {
      title: "Apa itu SVG Converter?",
      what: "SVG adalah gambar vektor berbentuk teks XML yang bisa diperbesar tanpa pecah. Alat ini merender SVG menjadi gambar piksel (PNG, JPG, atau WEBP) dengan sisi terpanjang 2048 piksel.",
      why: ["Situs, dokumen, atau media sosial tidak menerima SVG", "Butuh gambar biasa dari logo atau ikon vektor", "Ingin pratinjau gambar di aplikasi yang tidak bisa membuka SVG"],
      note: "JPG membuat latar transparan menjadi putih. Demi keamanan, SVG yang berisi script, entity XML, atau link eksternal ditolak. Font yang tidak ada di server bisa diganti font lain.",
    },
    en: {
      title: "What is SVG Converter?",
      what: "SVG is a vector image written as XML text that scales without losing sharpness. This tool renders an SVG into a pixel image (PNG, JPG or WEBP) with the longest side at 2048 pixels.",
      why: ["A website, document or social network doesn't accept SVG", "You need a regular image from a vector logo or icon", "You want a preview in an app that can't open SVG"],
      note: "JPG turns a transparent background white. For safety, SVGs containing scripts, XML entities or external links are rejected. Fonts missing on the server may be substituted.",
    },
  },
};

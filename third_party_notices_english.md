# Third-Party Notices

🌐 **Language:** [Indonesia](THIRD_PARTY_NOTICES.md) | **English**

AQvert's own source code is licensed under the **MIT License** (see [LICENSE](LICENSE)). AQvert relies on external libraries and programs that are **not bundled in this repository**: they are installed separately via `pip`, `npm`, or system package managers and remain governed by their respective licenses.

This list was compiled on December 14, 2026. Licenses and versions may change, so run the commands in the "Re-verifying Licenses" section before publishing a new release.

> This document is a technical note, not legal advice. If you plan to distribute AQvert as a packaged bundle or operate it as a commercial service, consult a legal professional.

## Python Libraries (`backend/requirements.txt`)

| Library | Used For | License |
|---|---|---|
| FastAPI | API framework | MIT |
| Uvicorn | ASGI server | BSD-3-Clause |
| python-multipart | Handling file uploads | Apache-2.0 |
| Pillow | All image features | MIT-CMU (HPND) |
| pillow-heif | HEIC to JPG/PNG | Source code is BSD-3-Clause, **but official binary wheels bundle libheif and libde265 (LGPL-3.0) as well as x265 (GPL-2.0 or later); per pillow-heif's notices, the bundled binary package as a whole is licensed under GPLv2** |
| CairoSVG | SVG Converter | LGPL |
| vtracer | PNG to SVG (optional) | MIT or Apache-2.0 |
| pypdfium2 | PDF Converter | BSD-3-Clause or Apache-2.0 (bundles PDFium, BSD-3-Clause) |
| pytest, pypdf | Testing only (`requirements-dev.txt`) | MIT, BSD-3-Clause |

## Frontend Libraries (`frontend/package.json`)

| Library | License |
|---|---|
| React, React DOM | MIT |
| Vite, @vitejs/plugin-react | MIT |

## External Programs Invoked as Separate Processes

| Program | Used For | License |
|---|---|---|
| FFmpeg | Video, audio, GIF | LGPL-2.1 or later, or GPL-2 or later, **depending on how it was built**. Builds from Debian/Ubuntu and many Windows distributions enable `--enable-gpl` (due to libx264), making them GPL-licensed |
| LibreOffice | Document Converter | MPL-2.0 (some components carry other licenses) |

AQvert only **invokes** these programs as external processes (without linking them into AQvert's codebase), allowing AQvert's own source code to remain under the MIT License.

## When the Above Licenses Apply

**Distributing only AQvert's source code (this repository).** None of the dependencies above are bundled. Users install them independently, so license obligations fall on the end user, and AQvert remains MIT-licensed.

**Running it locally or hosting it as an online web service.** GPL/LGPL obligations triggered by "distribution" generally do not apply because you are not distributing copies of the binaries. No AGPL-licensed libraries are used in this project (PyMuPDF was intentionally avoided due to its AGPL license).

**Distributing Docker images, installers, or pre-built packages.** In this scenario, you are redistributing FFmpeg, LibreOffice, HEIC libraries, and other dependencies, meaning their license obligations apply to you. Generally, this requires:
- Including the license texts and copyright notices for each component, and
- For GPL/LGPL components: providing the corresponding source code or a written offer to provide it.

The simplest approach is **not to publish pre-built images**, and instead share the `Dockerfile` so users build the image themselves. If you still wish to distribute pre-built images, seek legal advice first.

**Regarding HEIC.** AQvert only needs to *read* HEIC files and never writes them. The GPL-licensed component inside the `pillow-heif` wheel (the x265 encoder) is not actually used. Decoder-only variants without x265 exist; if you wish to avoid GPL obligations on this front, look into those variants (their quality and security have not been evaluated in this project).

## Re-verifying Licenses

```bash
# Python (run inside the backend virtual environment)
pip install pip-licenses
pip-licenses --format=markdown

# Frontend (inside the frontend folder)
npx license-checker --summary

# Bundled libraries inside pillow-heif
#   check  <venv>/Lib/site-packages/pillow_heif-*.dist-info/licenses/LICENSES_bundled.txt   (Mac/Linux: lib/python3.x/site-packages/...)

# Is your FFmpeg a GPL build? Look for --enable-gpl
ffmpeg -version
```
# Offline Fieldwork Core

**Version:** `0.1.0-alpha.2-dev` (development branch, unreleased) — experimental, not for production or sensitive data.

A small, dependency-free browser toolkit and demonstration application for offline field photo documentation, location capture, watermarks, local storage, and portable exports. Intended for surveys, inspections and activity logs where connectivity is unreliable. It is currently a reference implementation with shared browser state, not a stable npm SDK or a general-purpose survey form builder.

## What is included

- Camera/gallery image input with optional device GPS and JPEG EXIF location/time extraction.
- Context snapshots and watermarked JPEGs, including labels for coordinate source and time.
- Local IndexedDB storage, latest-photo recovery, filtered lists and recoverable trash.
- Separate metadata-only JSON and batch JPEG ZIP downloads.
- Full backup ZIP with SHA-256 and CRC checks, and merge-only restore of its own backup format.
- Application asset caching through a service worker after an initial successful visit.
- Session diagnostics and validation helpers; no external libraries, API keys or backend required.

The current interface is in Indonesian. The modules are plain JavaScript and the root page is a runnable demo. A region name is supplied by the user, not inferred from GPS. Photos may contain location data; read [privacy](docs/privacy.md) before use.

## Run locally

Clone or download the repository, open a terminal in the extracted folder and run:

```sh
python -m http.server 8080 --bind 127.0.0.1
```

Open `http://localhost:8080/` (or `http://127.0.0.1:8080/`). Keep using the same origin. For a phone, use trusted HTTPS hosting or a suitable trusted local HTTPS server; plain HTTP on a LAN IP does not generally qualify for device geolocation or service workers. No build or install is required for the app itself.

For a hosted demo, GitHub Pages can serve the repository root (`main`, `/ (root)`). The [live demo](https://bakakirito7-create.github.io/offline-fieldwork-core/) is hosted on GitHub Pages. Wait for the app's offline-cache status, then test a reload without internet. Offline use depends on browser storage retention; the browser can evict data. GPS availability depends on the device and permission.

## Try the demo

Use fictitious context such as `Site A` / `Zone 1`. Select a synthetic JPEG, verify the watermark, export JSON and the photo ZIP, then make a full backup. Do not publish exported data. See [user guide](docs/user-guide.md) and [architecture](docs/architecture.md).

## Development and tests

```sh
node --test tests/core.test.cjs
```

Node.js 22+ recommended. Optional browser smoke test: install Python Playwright and Chromium, then run `python tests/browser_smoke.py`. See [test report](docs/test-report.md) for what was actually verified and the remaining Android and browser release gates. The initial GitHub Actions core and browser jobs passed; the maintainer also reported 12/12 mobile checks passed. See the test report for scope and limitations.

## Limits and roadmap

- No server, cloud sync, authentication, production data migration, encrypted backups, reverse geocoding, or general record-form system.
- ZIP uses stored entries, at most 256 MiB / 5,000 entries; input image files are limited to 25 MiB. Large photos and backups may exceed mobile memory or storage quota.
- Backups are portable only within this alpha format. This development branch requires Web Locks in a secure context for a single active editing tab. Close other tabs (including older alpha.1 pages) before use; reload to transfer ownership. Older versions do not participate in the lock. Database and backup format remain unchanged. Do not rely on the demo for sole copies of important data. The latest original image, not every original, is included in full backup. Checksums detect corruption, not malicious alteration.
- Initial mobile and browser checks passed; broader compatibility, stress tests and security review remain pending. See [roadmap](ROADMAP.md).

Try the [voluntary field trial](docs/field-trial.md) and report actual results through [GitHub Issues](https://github.com/bakakirito7-create/offline-fieldwork-core/issues/new/choose).

Contributions: [CONTRIBUTING.md](CONTRIBUTING.md). Security: [SECURITY.md](SECURITY.md). License: [MIT](LICENSE).

## Bahasa Indonesia

Proyek demonstrasi dokumentasi foto lapangan berbasis browser, dengan GPS opsional, watermark, penyimpanan IndexedDB, ekspor JSON dan ZIP foto terpisah, cadangan serta cache aplikasi. Jalankan dengan server lokal atau HTTPS yang tepercaya; gunakan data fiktif. Versi ini masih alpha dan bukan sistem produksi. Panduan: [docs/user-guide.md](docs/user-guide.md).

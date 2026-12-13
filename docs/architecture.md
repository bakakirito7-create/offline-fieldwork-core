# Architecture

The demo is served from the repository root; no bundler is needed. Scripts run as classic deferred scripts in the order defined in `index.html`. The current alpha uses shared lexical state, so loading a single file alone is not a supported SDK interface.

| File | Responsibility |
|---|---|
| `src/archive.js` | ZIP32 stored-entry reading/writing, path validation, CRC32, SHA-256 |
| `src/exif.js` | Bounded JPEG TIFF/EXIF extraction (time/location) |
| `src/storage.js` | IndexedDB open and transaction helpers |
| `src/validation.js` | Input schema and backup checks, merge transaction guard |
| `src/protection.js` | Filter, batch export, backup, restore, trash, context snapshots |
| `src/app.js` | GPS, image ingestion, watermark canvas, draft, UI orchestration and session logs |
| `src/offline.js`, `sw.js` | Service worker registration and static asset cache |

IndexedDB name: `offline-fieldwork-core-demo-v01`. Stores: `photos` (watermarked JPEG and metadata), `trash`, `drafts` (latest original and context). UUID v4 identifies each image; location data has `device`, `exif`, or `manual` source. `owner_record_id` remains null until record adapters exist. UTC timestamps are serialized as ISO strings; display and date filter use the device timezone. EXIF may lack timezone information. Context belongs to each photo at capture; later active-context edits do not rewrite earlier images.

Formats: `offline_fieldwork_diagnostic` (JSON metadata only), `offline_fieldwork_documentation` (photo ZIP + manifest), `offline_fieldwork_backup` (backup ZIP, manifest version 1). Restore accepts only its own backup family with stored ZIP entries; it verifies CRC, SHA-256 and metadata, then merges without intentionally replacing existing IDs. It does not implement authenticated backup provenance, encryption or full external-file sanitization. A separate database and format avoid accidental mixing with nonpublic source data. No migration from other formats is offered.

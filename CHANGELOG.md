# Changelog

## 0.1.0-alpha.2-dev — unreleased

- Require an exclusive browser editing-session lock before opening the database; competing tabs are blocked until reloaded after the active tab closes.
- Reject active-photo writes when the same ID already exists in trash within a single IndexedDB transaction.
- Extend browser regression checks for blocked tabs, ownership transfer and rejected trash resurrection. CI and physical-device results for this branch are pending.
- Validate backup manifest topology, duplicate IDs and paths, draft/trash conflicts and image decoding/dimensions before database writes. Add regression tests for malformed backup rejection.
- Preserve legacy backups with unfinished UI settings; omit invalid optional settings in new backups. Add a transaction-abort regression test (not a real quota-exhaustion test).
- Retain database identity and backup format. Web Locks support is required; close older alpha.1 tabs before testing this build.

## 0.1.0-alpha.1 — pre-release candidate

- Extracted a separate public-facing prototype from an existing field documentation core; generalized domain labels and identifiers and isolated the database/backup format.
- Separated archive, EXIF, storage, validation, protection, controller and offline registration sources.
- Added offline asset caching, responsive demo, opt-in device GPS, backup schema checks, image input limits and restore transaction rechecks.
- Added public documentation, tests and CI configuration.
- Initial CI core and browser checks passed, GitHub Pages deployment succeeded, and the maintainer reported 12/12 mobile functional checks passed on 13 December 2026.
- Remaining stable-release gates: broader device coverage, stress and security tests. No independent security certification.

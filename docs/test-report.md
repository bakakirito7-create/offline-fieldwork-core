# Test report — 0.1.0-alpha.1

## Verified in the preparation environment

| Check | Result |
|---|---|
| Node syntax checks of all browser JavaScript and service worker | PASS |
| CRC32 / SHA-256 known vectors | PASS |
| ZIP round-trip (250 synthetic 150 KiB entries plus manifest) | PASS |
| Corrupt / truncated ZIP, duplicate and traversal paths | PASS |
| Record and context validation, invalid GPS bounds | PASS |
| Draft validation, unsafe MIME, size and location | PASS |
| Malformed/non-JPEG EXIF inputs handled without throw | PASS |
| HTML IDs and local script references, service worker script list | PASS |
| Browser smoke script Python syntax | PASS |

`node --test tests/core.test.cjs`: 7 tests passed, 0 failed. The 250-entry test uses arbitrary synthetic bytes, not actual Android photographs; it is not a mobile performance benchmark.

## Initial environment limitations (historical)

Chromium launched in the preparation environment, but navigation to both loopback and an intercepted synthetic HTTPS test origin failed with `ERR_BLOCKED_BY_ADMINISTRATOR`. No browser integration result was obtained in that preparation environment. Subsequent GitHub CI and maintainer tests are recorded below. The automated browser smoke test uses synthetic JPEGs and simulated geolocation.

## GitHub and maintainer results — 13 December 2026

- Tested source commit: [`ee5c707`](https://github.com/bakakirito7-create/offline-fieldwork-core/commit/ee5c707571b8c04f29a10593dc670971e82954dd).
- [GitHub Actions run 49131161882](https://github.com/bakakirito7-create/offline-fieldwork-core/actions/runs/49131161882): core and browser jobs completed successfully.
- [GitHub Pages deployment 49132097608](https://github.com/bakakirito7-create/offline-fieldwork-core/actions/runs/49132097608): successful. Maintainer confirmed the hosted page and offline cache checks passed.

### Mobile functional checks (maintainer-reported, not independently reproduced)

| Check | Result |
|---|---|
| Automatic GPS and location permission | PASS |
| Camera photo capture | PASS |
| Gallery photo input | PASS |
| Identity and GPS watermark | PASS |
| Automatic photo storage | PASS |
| Recovery after Chrome closes | PASS |
| Metadata-only JSON export | PASS |
| Batch photo ZIP download | PASS |
| Full backup ZIP | PASS |
| Restore without duplicates | PASS |
| Move to trash and recover | PASS |
| Capture and storage while offline | PASS |

**12/12 reported PASS.** No failures reported. Device model, browser version and detailed test logs were not supplied.

## Remaining extended verification

| Scenario | Status |
|---|---|
| EXIF edge cases, GPS denial, manual coordinates across devices | Pending |
| IndexedDB origin isolation and quota stress | Pending |
| Service worker version updates and cache eviction | Pending |
| Backup conflicts, draft edge cases, malformed inputs | Pending |
| Filter/page navigation stress tests | Pending |
| Mobile UI and storage limits; 25/100/250 actual photos | Pending |
| Multiple-tab races and untrusted archive fuzzing | Pending |

The alpha is suitable for review and experimental testing only. Stable `v0.1.0` requires the release checks below and additional security review. No independent security certification is claimed.

## Manual regression checklist

1. Open trusted HTTPS on Android Chrome, check diagnostics and cache-ready status. Open only one tab. Use a fresh origin/profile and fake locations.
2. Capture with GPS unchecked, then checked; verify that source and timestamp labels are accurate. Try permission denial and airplane mode. Test gallery images with and without EXIF, manual GPS and removal.
3. Enter different context for two photos; verify that the first photo stays unchanged. Close/reopen browser, compare preview and counts.
4. Export data-only JSON and selected/filtered/all ZIPs; compare IDs, hashes and file counts.
5. Generate a full backup including latest original and trash; restore in another clean browser profile. Repeat restore and confirm no duplicate records. Test corrupt archive and conflicting IDs. Verify original, watermark and metadata independently.
6. Test recoverable trash, date filtering, paging, and local storage pressure. Test 25, 100 and 250 real but non-sensitive photos. Export in smaller batches if required.
7. Test offline reload after service worker activates, update to a new cache version, and check that IndexedDB remains intact.
8. Run CI and review every failure. Do not publish a stable release until regressions and security checks pass.

## Alpha.2 development branch (unreleased)

- [PR #3](https://github.com/bakakirito7-create/offline-fieldwork-core/pull/3) contains the exclusive editing-session lock, atomic trash guard and stricter backup validation.
- [CI run 49134672265](https://github.com/bakakirito7-create/offline-fieldwork-core/actions/runs/49134672265) and [CI run 49135329768](https://github.com/bakakirito7-create/offline-fieldwork-core/actions/runs/49135329768): core and Chromium smoke jobs passed for the initial storage guard and backup-validation commits respectively. These are synthetic browser tests, not new physical phone results.
- Subsequent compatibility and transaction-abort regression changes require their own CI result. Actual mobile quota exhaustion, cross-browser Web Locks support, upgrade/cache transitions and additional security review remain pending. Do not merge to the live demo until release gates are reviewed.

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

## Not verified / release gates

Chromium launched in the preparation environment, but navigation to both loopback and an intercepted synthetic HTTPS test origin failed with `ERR_BLOCKED_BY_ADMINISTRATOR`. Therefore the browser smoke test and physical device test are **not passed**. The included browser smoke test uses synthetic JPEGs and simulated geolocation; even when it passes, it does not certify real device GPS or camera capture. The GitHub Actions workflow has not run yet.

| Scenario | Status |
|---|---|
| Actual mobile camera, automatic GPS opt-in, EXIF and manual coordinates | Pending |
| IndexedDB save, closing/reopening browser, origin isolation | Pending |
| Service worker initial load, offline reload and updates | Pending |
| Batch export, backup and restore including draft, duplicates/conflicts | Pending |
| Trash and restore, filter/page navigation | Pending |
| Mobile UI and storage limits; 25/100/250 actual photos | Pending |
| Multiple-tab races and untrusted archive fuzzing | Pending |
| GitHub Pages deployment and CI result | Pending |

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

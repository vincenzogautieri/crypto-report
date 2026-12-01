# Changelog

## 2.0.0 — Portfolio Edition (2026-12-01, prepared for release)

### Added
- Offline demo with 100 synthetic assets, keyless and authenticated API modes.
- Configurable basket size, volume threshold, output folder and run interval.
- Structured JSON output and unique UTC filenames.
- 16 automated tests, offline GitHub Actions workflow and bilingual documentation.

### Changed / fixed
- Corrected one-unit basket return using estimated previous prices.
- Migrated to CoinMarketCap v3 with numeric/string status-code compatibility and list/dictionary quote support.
- Added input validation, duplicate-ID checks, request timeout and safe HTTP diagnostics.
- Ranked positive and negative movers separately; sorted basket membership by market rank.
- Default execution is now a single run, not an infinite loop.

### Verification
- All 16 tests passed in GitHub Codespaces on Python 3.14.
- Offline demo and live keyless v3 request accepted 100/100 records.
- An HTTP 429 was observed before a successful request.

### Known limitations / breaking changes
- No automatic rate-limit retries; authenticated live access and CI run status remain to be verified.
- JSON structure differs from the original text-based report.
- No production certification or independent security audit; dependencies are not pinned.
- Live market data may not be redistributed without appropriate rights.

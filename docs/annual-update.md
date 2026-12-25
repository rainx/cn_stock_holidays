# Agent-operated calendar updates

The Agent initiates updates and pushes release tags; GitHub CI tests, builds and
publishes via the existing Trusted Publisher. No GitHub schedule is required.

1. Fetch the remote and inspect local changes. Preserve unrelated work.
2. Determine the next calendar year from Asia/Shanghai time. Fetch
   https://www.tdx.com.cn/url/holiday/ (GBK; embedded textarea#data contains
   pipe-delimited records). Distinguish mainland stocks, Hong Kong securities,
   Stock Connect, derivatives and settlement calendars. Verify full/half-day flags.
3. Obtain original SSE/SZSE annual closure notices and HKEX **securities market**
   circulars, including amendments. Compare complete date sets. Government holidays
   or a third-party forecast alone do not establish an exchange calendar.
4. November 23: mainland forecasts from TDX may be published ONLY in a PEP 440
   prerelease (for example 2.1.8rc1), with explicit provisional source metadata,
   README and bilingual Changelog notices. Hong Kong needs official confirmation.
   December 25: compare the complete mainland calendar against both SSE and SZSE
   official annual notices and amendments. If identical, publish the corresponding
   final version without changing dates; if different, correct dates and tests first.
   Missing or conflicting official notices block final promotion. Never relabel an
   existing PyPI upload. A final promotion is a new release even without date changes.
   Keep official source URLs and year-specific full/half-day fixtures in docs.
   Preserve unverified historical years rather than applying today's rules backwards.
5. Add regression tests for full-year sets and changed trading-day behavior.
   Test from package files in an isolated HOME so stale user caches cannot mask data.
6. Bump the patch version in pyproject.toml and uv.lock; update both Changelogs.
   Run uv sync --dev, uv run pytest, uv run black --check . and uv build.
   Verify wheel and sdist contain the intended data; install the wheel in a clean
   environment and exercise the public calendar API.
7. Commit and push to main only after validation. Create and push the matching
   vX.Y.Z tag as the authenticated Agent user. Do not create a duplicate GitHub
   Release event: both tag pushes and published releases trigger the current CI.
8. Wait for the exact tag's CI through test, build and publish. On failure inspect
   logs, correct the cause and retry safely. Never move a published version's tag
   or replace published files; use a new patch if contents must change.
9. Query PyPI for the exact version, compare both distribution SHA256 hashes to
   the successful CI build artifacts, then install that version from PyPI in a clean
   temporary environment outside the checkout. Verify installed version, both data
   files, and changed API behavior. Only then report publishing as verified.
10. No changed data means no new version, except provisional-to-final promotion. Report pending official announcements,
    unresolved historical coverage, failed checks and failed publication accurately.

## 2026-11-23 run

HKEX 2024–2027 fixtures were checked against the original securities circular PDFs.
The 2024 and 2025 records required corrections; 2026 already matched. The official
2027 Hong Kong calendar is included. Mainland 2027 is pending: SSE's annual page
still displays 2026 and no SSE/SZSE 2027 annual notice was found. TDX already lists
2027 mainland dates, but these were deliberately not promoted to verified data.
Hong Kong years before 2024 have not been comprehensively re-audited.


## Two-stage policy adopted 2026-11-23

The maintainer explicitly authorized TDX mainland forecasts in November prereleases.
`docs/mainland-calendar-2027.json` stores the provisional dates and source records.
The latest November release is 2.1.8rc2 (Hong Kong half-day neighbor-query fix);
its intended official successor is 2.1.8 (choose a
new unused final version if intervening releases occupy it). Compare calendar dates,
not binary package hashes, when deciding whether the official calendar differs.
Finalization must set status to confirmed and record both official source URLs.
Do not replace historical dates unless backed by evidence. Retain forecast records
for comparison. Main-branch raw downloads and existing remote sync expose forecast
data immediately; default pip upgrades normally continue to use stable releases.
Both annual Agent runs are scheduled at 09:00 Asia/Shanghai. If December 25 notices
are unavailable, report incomplete verification and retain prerelease status.

The December verification must include full-year previous/next trading-day checks
for both markets, including half-day sessions and date/datetime inputs, as covered
by tests/trading_day_neighbors_test.py.


## 2026-12-25 official verification

SSE and SZSE annual notices published December 23 were parsed independently.
Both yield the same 18 weekday closures as the saved November TDX forecast:
no added or removed dates. HKEX 2027 original securities circular was rechecked
and still matches 13 closures and 3 half-days; no revisions were found in this check.
Version 2.1.8 promotes RC2 to stable without changing either calendar data file.
Source hashes, closure excerpts, expanded ranges and comparisons are retained in
docs/mainland-calendar-2027.json. Earlier HK history before 2024 remains unaudited.

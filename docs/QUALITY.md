# Quality assurance / Qualitätssicherung

The original build and HTTP smoke test succeeded on GitHub Actions:
https://github.com/Bin-Zor/First_P/actions/runs/46771058665

The expanded CI workflow builds with warnings treated as errors, checks JS and Python syntax, publishes a framework-dependent package, and runs integration and Chromium browser tests against that package with isolated temporary data.

## Test coverage
- HTTP startup, homepage and security headers.
- CRUD, invalid/missing/oversized field values, malformed JSON, HTTP status codes.
- Concurrent writes, unique IDs and preservation of records.
- Persistence of updates and deletions across application restarts.
- Browser CRUD, search, statistics, HTML escaping and a narrow viewport.

See the latest Actions run for actual pass/fail evidence. The test scripts do not imply a successful run. No production security certification, load test, full accessibility audit, or authentication test is claimed.

## Deployment gate
The demo has no authentication or authorization; keep it on localhost and use fictional data. A successful CI run uploads a downloadable package. Public deployment of the server requires authentication, TLS, a production database and a configured hosting provider.

# Open Legal Codes integration: discovery phase

Run with Python 3:
```sh
python scripts/probe_open_legal_codes.py --output discovery.json
```

The lookup URL and response contract are hypotheses until checked against the current provider documentation and live responses. A 200 is not proof of city coverage; a 202 is pending. Inspect jurisdiction identity, completeness, canonical publisher URL, terms, and freshness before proceeding. Do not commit raw provider responses until storage and redistribution rights are confirmed. No upstream source code is incorporated yet; verify its current license and retain required notices if reused.

Phase 2: implement a provider adapter based on verified endpoints and fixtures; retain original bytes and hashes in an authorized evidence store, record retrieval and effective dates separately, validate official sources, compare only complete like-for-like snapshots, and distinguish missing sections from verified repeals. Alerts require review and must not claim legal invalidity. Keep production and existing archive unchanged until tests and review pass.

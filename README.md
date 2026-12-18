# wam.run — Execution technical reference v0.1

Independent public informational frontend for World Action Model execution, evaluation and reproducibility. No public inference, node dispatch, benchmark catalogue or robot control service. The experimental engineering branch is separate. Technical reference pages are fixed site documentation; articles, editorial review and publication belong to the shared CMS, not this repository.

## Build and validate

Node.js 22+ and Python 3.9+ (standard library); no npm dependencies, database, shared workspace or sibling checkout.

```sh
npm test
python -m http.server 8100 --bind 127.0.0.1 --directory dist
```

The test simulates production-main, non-main production, preview and local builds. It verifies route ownership, canonical metadata, exact sitemap, link integrity, static security policies and documentary contract boundaries. The candidate production-main sitemap lists ten technical reference routes; the unpopulated evidence area remains noindex and outside the sitemap. Preview, non-main and local builds remain noindex with no sitemap. Noindex is not authentication. Release requires owner review and actual deployed HTTP acceptance. PR CI also runs a disposable Chromium smoke check against locally built preview HTML; no new browser package, live service or credential.

## Public and editorial boundaries

The local frontend uses English technical reference copy, without importing manuscripts, model data or runtime artifacts. Shared CMS delivery and admission remain separately governed. No CMS credentials, new gateway, editorial database or direct database changes. Research owns scientific questions and results; Knowledge owns model records and lineage; Execution owns execution documentation and evidence semantics.

See `site-policy.json` for routes, `docs/WAM-PUBLIC-01D.md` for SEO/security and `contracts/README.md` for the offline/simulation documentary draft. The static site is deployed independently; CI does not establish production HTTP/browser acceptance or scientific validity.

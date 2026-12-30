# `ecci-public-snapshot-verifier`

Zero-dependency Python (`stdlib`) CLI verifier for the public **E-CCI — Energy Capital Convergence Index** snapshot published by **The Conscient Group LLC** (operated by **Metatron**).

Verifies:
1. Required schema fields and non-negative numeric invariants against `schema/ecci-snapshot-v1.schema.json`.
2. Exact cryptographic integrity of `canonical_sha256` and `payload_sha256` over `canonical_json` (`UTF-8`).
3. Recomputed canonical JSON serialization (`sort_keys=True`, `separators=(",", ":")`, `ensure_ascii=False`) excluding signature wrapper fields.
4. Presence of mandatory statutory-authority and non-affiliation disclosures (`15 U.S.C. § 80b-2(a)(11)(D)` and `17 U.S.C. § 105`).

## Verified Public-Record Snapshot Scope

- **18** public-record series; **1,575,811** indexed public records.
- **6,216** FERC & State PUC non-CEII orders (latest `2026-12-23`); **3,513** FERC ER/EL dockets (`3,056` ER-only).
- **257** tracked operators; **31,099** spatially linked entities.
- **76,629** DHS/HIFLD Open transmission segments (`52,244 >= 230 kV`); **77,837** archived, non-authoritative HIFLD substation mirror nodes.
- **Texas statutory filings:** `222` active Tex. Tax Code § 151.3595 campuses (`144` attributed across `26` parent operators; `14` expired excluded), `35` JETI projects (`$161.20B` total; `11` power plants = `$15.39B`, incl. JETI J0022 Energy Forge One `$6.503B`), `17` PUCT large-load dockets (`6` PURA § 39.169, incl. PUCT Docket 59399 — **pending agency review; no final order**), `77` utility-scale TDLR shell filings, and `21` corporate TCEQ NSR air permits.
- **SEC EDGAR verbatim power rates:** Vistra `$43.00–$48.00/MWh`, Riot `$43.95/MWh` (`$55.90/MWh` peak), Constellation nuclear/fleet disclosures; `IRC § 45U` (`$15.00/MWh` credit) strictly isolated.

## Quick Start

```bash
# Verify the live public snapshot endpoint
python verify_snapshot.py

# Verify a custom URL or saved local snapshot file
python verify_snapshot.py --url https://energycapitalindex.com/api/ecci-snapshot-v1.json --json
python verify_snapshot.py --file ./snapshot.json
```

Exit code `0` indicates cryptographic and schema verification passed; non-zero indicates tampering, corruption, or schema mismatch.

## Official E-CCI Channels & Parent Flywheel

- **Canonical Index:** `https://energycapitalindex.com/`
- **Research Monographs (12):** `https://energycapitalindex.com/briefs`
- **Methodology & Glossary:** `https://energycapitalindex.com/methodology`
- **Dataset Catalog (6 Domain Datasets):** `https://energycapitalindex.com/datasets`
- **Press & Media Kit:** `https://energycapitalindex.com/press`
- **Machine-Readable Discovery:** [Knowledge Graph (`graph.json`)](https://energycapitalindex.com/graph.json) · [`llms.txt`](https://energycapitalindex.com/llms.txt) · [Atom Feed (`feed.xml`)](https://energycapitalindex.com/feed.xml) · [Agent Card](https://energycapitalindex.com/.well-known/agent-card.json)
- **LinkedIn:** [E-CCI — Energy Capital Convergence Index](https://www.linkedin.com/company/energycapitalindex) (Org ID `144321807`)
- **Substack Dispatch:** [`energycapitalindex.substack.com`](https://energycapitalindex.substack.com) ([RSS Feed](https://energycapitalindex.substack.com/feed) · Author: *E-CCI Editorial Desk*)
- **Bluesky:** [`@energycapitalindex.com`](https://bsky.app/profile/energycapitalindex.com) (DNS-verified DID: `did:plc:fetcjrungsc4wxhms5telz5o`)
- **Parent Organization:** [The Conscient Group LLC](https://theconscientgroup.com/) ([Portfolio Entity Lattice `graph.json`](https://theconscientgroup.com/graph.json) · [GitHub](https://github.com/Conscientgroup))

## Legal Boundary, Non-Affiliation & Licensing

- **Software License:** Apache License 2.0 (`LICENSE`).
- **Sovereign IP Boundary (`17 U.S.C. § 101`):** Apache-2.0 applies solely to this lightweight verification CLI and JSON Schema. It does **not** grant rights to the Metatron platform, ontology, scoring logic, or commercial subscription services, which remain 100% owned by The Conscient Group LLC. Underlying federal filings remain public records under `17 U.S.C. § 105`; Texas state agency filings remain public records under `Tex. Gov't Code § 2054.126` and `Ch. 552`.
- **Impersonal Publisher & Four-Party Non-Affiliation (`15 U.S.C. § 80b-2(a)(11)(D)`):** Informational research index only — not investment, financial, legal, or trading advice. Not affiliated with Energy Capital Partners (ECP), Convergent Energy and Power (PEAK IQ), Engineering, Compliance, & Construction, Inc. (environmental ECCI / `ecci.com`), ERCOT, FERC, PUCT, or any federal or Texas state agency.

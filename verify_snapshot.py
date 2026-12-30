#!/usr/bin/env python3
"""Zero-dependency CLI verifier for the E-CCI public snapshot JSON.

Validates:
- Required top-level and sources_summary keys + numeric invariants
- SHA-256 digest of `canonical_json` (UTF-8) == `canonical_sha256` == `payload_sha256`
- Recomputed canonical serialization of payload fields matches `canonical_sha256`
- Mandatory statutory-authority & non-affiliation disclosures

License: Apache-2.0 (applies solely to this verifier CLI; platform IP retained by
The Conscient Group LLC under 17 U.S.C. § 101).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import urllib.request
from pathlib import Path
from typing import Any

DEFAULT_URL = "https://energycapitalindex.com/api/ecci-snapshot-v1.json"

REQUIRED_TOP = (
    "schema_version",
    "generated_by",
    "publisher",
    "canonical_url",
    "provenance_tier",
    "edict_authority",
    "sources_summary",
    "verified_primary_exemplars",
    "commercial_terms",
    "mandatory_disclaimer",
    "signed_at_utc",
    "canonical_json",
    "canonical_sha256",
    "payload_sha256",
)

REQUIRED_SUMMARY_INTS = (
    "clear_datasets",
    "clear_indexed_rows",
    "tracked_entities",
    "ferc_puc_edicts",
    "ferc_er_el_dockets",
    "ferc_er_only_dockets",
    "spatial_headroom_linked_entities",
    "tx_comptroller_active_campuses",
    "tx_comptroller_expired_or_superseded",
    "tx_resolved_active_campuses",
    "tx_resolved_corporate_parents",
    "tx_jeti_projects_total",
    "tx_jeti_electric_gen_projects",
    "tx_jeti_electric_gen_investment_usd",
    "tx_puct_large_load_dockets",
    "tx_tdlr_utility_scale_filings",
    "tx_tceq_corporate_nsr_permits",
)

WRAPPER_FIELDS = {"canonical_json", "canonical_sha256", "payload_sha256"}


def verify_snapshot_obj(doc: dict[str, Any]) -> dict[str, Any]:
    errors: list[str] = []

    if not isinstance(doc, dict):
        return {"ok": False, "errors": ["Root JSON value must be an object."]}

    for key in REQUIRED_TOP:
        if key not in doc:
            errors.append(f"Missing required field: {key}")

    if doc.get("schema_version") != "ecci_panel_pack_v1":
        errors.append(f"Unexpected schema_version: {doc.get('schema_version')!r}")
    if doc.get("publisher") != "The Conscient Group LLC":
        errors.append(f"Unexpected publisher: {doc.get('publisher')!r}")
    if doc.get("provenance_tier") != "STATUTORY_PUBLIC_RECORD_ONLY":
        errors.append(f"Unexpected provenance_tier: {doc.get('provenance_tier')!r}")

    summary = doc.get("sources_summary")
    if not isinstance(summary, dict):
        errors.append("sources_summary must be an object.")
    else:
        for k in REQUIRED_SUMMARY_INTS:
            val = summary.get(k)
            if not isinstance(val, int) or isinstance(val, bool) or val < 0:
                errors.append(f"sources_summary.{k} must be a non-negative integer, got {val!r}")
        if not isinstance(summary.get("latest_edict_filed_date"), str):
            errors.append("sources_summary.latest_edict_filed_date must be a string.")
        if (
            isinstance(summary.get("tx_resolved_active_campuses"), int)
            and isinstance(summary.get("tx_comptroller_active_campuses"), int)
            and summary["tx_resolved_active_campuses"] > summary["tx_comptroller_active_campuses"]
        ):
            errors.append("tx_resolved_active_campuses cannot exceed tx_comptroller_active_campuses.")

    exemplars = doc.get("verified_primary_exemplars")
    if not isinstance(exemplars, list) or len(exemplars) == 0:
        errors.append("verified_primary_exemplars must be a non-empty list.")
    else:
        for i, ex in enumerate(exemplars):
            if not isinstance(ex, dict):
                errors.append(f"Exemplar[{i}] must be an object.")
                continue
            for ek in ("exemplar_id", "jurisdiction", "primary_docket_or_id", "entity_or_counterparty", "record_fact", "authority", "source_url"):
                if not ex.get(ek):
                    errors.append(f"Exemplar[{i}] missing {ek}")
            if str(ex.get("primary_docket_or_id", "")).strip() == "PUCT Docket 59399":
                fact_low = str(ex.get("record_fact", "")).lower()
                if "pending" not in fact_low or "no final order" not in fact_low:
                    errors.append("PUCT Docket 59399 exemplar must state 'pending' and 'no final order'.")

    disc = str(doc.get("mandatory_disclaimer", ""))
    for needle in ("80b-2(a)(11)(D)", "ECP", "Convergent", "ecci.com", "ERCOT", "FERC", "PUCT"):
        if needle not in disc:
            errors.append(f"mandatory_disclaimer missing required token: {needle}")

    cj = doc.get("canonical_json")
    reported_canon = doc.get("canonical_sha256")
    reported_payload = doc.get("payload_sha256")

    computed_from_str = None
    computed_from_obj = None
    if isinstance(cj, str) and isinstance(reported_canon, str):
        computed_from_str = hashlib.sha256(cj.encode("utf-8")).hexdigest()
        if computed_from_str != reported_canon:
            errors.append(f"SHA-256 mismatch on canonical_json: computed={computed_from_str} reported={reported_canon}")
        if reported_payload != reported_canon:
            errors.append(f"payload_sha256 ({reported_payload}) != canonical_sha256 ({reported_canon})")
        try:
            parsed_cj = json.loads(cj)
            re_canon = json.dumps(parsed_cj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
            computed_from_obj = hashlib.sha256(re_canon.encode("utf-8")).hexdigest()
            if computed_from_obj != reported_canon:
                errors.append(f"Re-serialized canonical_json SHA-256 mismatch: {computed_from_obj} != {reported_canon}")
            # Verify wrapper fields match parsed canonical payload field-by-field
            for k, v in doc.items():
                if k in WRAPPER_FIELDS:
                    continue
                if k not in parsed_cj or parsed_cj[k] != v:
                    errors.append(f"Top-level field '{k}' diverges from signed canonical_json payload.")
        except json.JSONDecodeError as exc:
            errors.append(f"canonical_json is not valid JSON: {exc}")

    return {
        "ok": len(errors) == 0,
        "schema_version": doc.get("schema_version"),
        "signed_at_utc": doc.get("signed_at_utc"),
        "reported_sha256": reported_canon,
        "computed_sha256": computed_from_str,
        "reserialized_sha256": computed_from_obj,
        "series_count": summary.get("clear_datasets") if isinstance(summary, dict) else None,
        "indexed_records": summary.get("clear_indexed_rows") if isinstance(summary, dict) else None,
        "ferc_puc_orders": summary.get("ferc_puc_edicts") if isinstance(summary, dict) else None,
        "errors": errors,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Verify E-CCI public snapshot JSON & SHA-256 digest.")
    src = ap.add_mutually_exclusive_group()
    src.add_argument("--url", default=DEFAULT_URL, help=f"Snapshot HTTPS URL (default: {DEFAULT_URL})")
    src.add_argument("--file", type=Path, help="Local snapshot JSON file to verify offline")
    ap.add_argument("--timeout", type=int, default=20, help="HTTP timeout seconds")
    ap.add_argument("--json", action="store_true", help="Emit JSON verification report")
    args = ap.parse_args(argv)

    if args.file:
        doc = json.loads(args.file.read_text(encoding="utf-8"))
        source_label = str(args.file)
    else:
        req = urllib.request.Request(args.url, headers={"User-Agent": "ecci-public-snapshot-verifier/1.0"})
        with urllib.request.urlopen(req, timeout=args.timeout) as resp:
            if resp.status != 200:
                print(f"[FAIL] HTTP {resp.status} fetching {args.url}", file=sys.stderr)
                return 2
            doc = json.loads(resp.read().decode("utf-8"))
        source_label = args.url

    result = verify_snapshot_obj(doc)
    result["source"] = source_label
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        status = "PASS" if result["ok"] else "FAIL"
        print(f"[{status}] {source_label}")
        print(f"  signed_at_utc : {result.get('signed_at_utc')}")
        print(f"  sha256        : {result.get('computed_sha256')}")
        print(f"  coverage      : {result.get('series_count')} series | {result.get('indexed_records')} records | {result.get('ferc_puc_orders')} orders")
        for err in result["errors"]:
            print(f"  ERROR: {err}", file=sys.stderr)
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())

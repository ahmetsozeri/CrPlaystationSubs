"""Usage: python diagnose.py [--json] -- checks local runtime only."""
import argparse
import json
from crps.diagnostics import evaluate, to_report, prove_offline_translation
from crps.settings import load_settings


def main(argv=None):
    parser = argparse.ArgumentParser(description="CrPlaystationSubs yerel sistem denetimi")
    parser.add_argument("--json", action="store_true", help="Makine okunur rapor")
    parser.add_argument("--prove", action="store_true", help="Seçili modelde gerçek yerel çeviri çalıştır")
    args = parser.parse_args(argv)
    settings = load_settings()
    result = evaluate(settings)
    proof = prove_offline_translation(settings) if args.prove else None
    if args.json:
        report = to_report(result)
        if proof: report["actual_inference"] = proof.__dict__
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        for row in result:
            print(f"[{row.status.upper()}] {row.item}: {row.detail}")
            if row.status != "ready" and row.action:
                print("    Yapılacak: " + row.action)
        if proof: print(f"[REAL INFERENCE] {proof.status}: {proof.result or proof.detail}")
    # Exit 2 for unavailable *selected* OCR/translation runtime; independent
    # PS5 and Android end-to-end checks are tracked but are not CLI failures.
    core = [p for p in result if p.status == "blocked" and
            p.item not in ("PS5 Remote Play video", "Android TV APK")]
    return 2 if core or (proof is not None and proof.status == "blocked") else 0


if __name__ == "__main__":
    raise SystemExit(main())

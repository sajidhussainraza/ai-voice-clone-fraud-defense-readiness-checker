#!/usr/bin/env python3
"""AI Voice Clone Fraud Defense Readiness Checker.

Audits a declared set of organisational controls (JSON) for readiness against
AI voice-cloning / deepfake-audio fraud: a cloned executive or family voice
urging an urgent payment, credential reset, or data release.

The tool reads only a local JSON file. It has no network code, makes no
calls, and never records or analyses real voices. It is a defensive
readiness auditor and teaching aid, not a deepfake detector.

Input format:
{
  "organization": "Example Org",
  "controls": {
    "callback_verification": true,
    "code_word_protocol": "partial",
    ...
  }
}
Each control value is true (in place), "partial", or false / absent.
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import sys

# id, category, weight, title, recommendation
CONTROLS = [
    ("callback_verification", "Verification", 14,
     "Callback verification on a known number",
     "Hang up and call back on a previously known number before acting on any voice-only request."),
    ("out_of_band_confirmation", "Verification", 12,
     "Out-of-band confirmation channel",
     "Confirm urgent voice requests through a second channel (app message, email, in person)."),
    ("code_word_protocol", "Verification", 10,
     "Family / team code word protocol",
     "Agree a rotating code word for genuine emergencies; never share it by voice note or chat."),
    ("dual_approval_payments", "Payment controls", 14,
     "Dual approval for payments",
     "Require two approvers for payments above a set threshold, whoever appears to ask."),
    ("payment_change_hold_period", "Payment controls", 10,
     "Hold period on new payees / bank-detail changes",
     "Delay first payments to new accounts and verify bank-detail changes independently."),
    ("executive_request_escalation", "Payment controls", 8,
     "Executive-request escalation path",
     "Give staff a no-blame escalation route when an 'executive' demands secrecy or speed."),
    ("staff_voice_clone_training", "Awareness", 8,
     "Staff voice-clone fraud training",
     "Train staff that a familiar voice is no longer proof of identity."),
    ("deepfake_awareness_drills", "Awareness", 6,
     "Simulated deepfake drills",
     "Run consented tabletop or simulated-call drills and measure verification behaviour."),
    ("caller_id_spoofing_controls", "Detection", 6,
     "Caller-ID spoofing awareness / controls",
     "Treat displayed numbers as untrusted; use carrier / PBX anti-spoofing features where available."),
    ("voice_biometric_risk_review", "Detection", 4,
     "Voice-biometric reliance reviewed",
     "Do not rely on voice biometrics alone; cloned audio can defeat naive voice checks."),
    ("fraud_incident_playbook", "Response", 5,
     "Voice-fraud incident playbook",
     "Document first-hour steps: freeze payment, preserve recordings, notify bank and police."),
    ("bank_fraud_escalation_path", "Response", 3,
     "Bank fraud escalation contacts ready",
     "Keep tested bank fraud-line contacts and account-freeze steps where finance staff can reach them fast."),
]

TOTAL_WEIGHT = sum(c[2] for c in CONTROLS)
assert TOTAL_WEIGHT == 100, TOTAL_WEIGHT


def normalise(value):
    """Return (fraction, status) for a declared control value."""
    if value is True:
        return 1.0, "in place"
    if isinstance(value, str) and value.strip().lower() == "partial":
        return 0.5, "partial"
    if value is False or value is None:
        return 0.0, "missing"
    raise ValueError(f"Invalid control value: {value!r} (use true, false, or \"partial\")")


def grade(score: float) -> str:
    if score >= 85:
        return "Ready"
    if score >= 65:
        return "Mostly ready"
    if score >= 40:
        return "Exposed"
    return "Critical"


def audit(data: dict) -> dict:
    if not isinstance(data, dict):
        raise ValueError("Input must be a JSON object.")
    controls = data.get("controls", {})
    if not isinstance(controls, dict):
        raise ValueError('"controls" must be a JSON object.')
    known = {c[0] for c in CONTROLS}
    unknown = sorted(set(controls) - known)
    if unknown:
        raise ValueError(f"Unknown control(s): {', '.join(unknown)}")

    findings = []
    score = 0.0
    by_category: dict[str, dict] = {}
    for cid, category, weight, title, recommendation in CONTROLS:
        fraction, status = normalise(controls.get(cid))
        earned = weight * fraction
        score += earned
        cat = by_category.setdefault(category, {"earned": 0.0, "possible": 0})
        cat["earned"] += earned
        cat["possible"] += weight
        findings.append({
            "id": cid,
            "category": category,
            "title": title,
            "status": status,
            "weight": weight,
            "earned": earned,
            "points_lost": weight - earned,
            "recommendation": recommendation if fraction < 1.0 else "",
        })

    # Rank fixes by points lost, heaviest first.
    fixes = sorted((f for f in findings if f["points_lost"] > 0),
                   key=lambda f: (-f["points_lost"], f["id"]))
    categories = {
        name: {
            "earned": round(v["earned"], 1),
            "possible": v["possible"],
            "percent": round(100 * v["earned"] / v["possible"], 1) if v["possible"] else 0.0,
        }
        for name, v in by_category.items()
    }
    score = round(score, 1)
    return {
        "organization": data.get("organization", "Unspecified"),
        "score": score,
        "grade": grade(score),
        "categories": categories,
        "findings": findings,
        "priority_fixes": [
            {"id": f["id"], "title": f["title"], "status": f["status"],
             "points_lost": f["points_lost"], "recommendation": f["recommendation"]}
            for f in fixes
        ],
    }


def render_text(result: dict) -> str:
    lines = [
        "AI Voice Clone Fraud Defense Readiness",
        f"Organization: {result['organization']}",
        f"Score: {result['score']:.1f}/100 ({result['grade']})",
        "",
        "Category scores:",
    ]
    for name, cat in result["categories"].items():
        lines.append(f"  {name}: {cat['earned']:.1f}/{cat['possible']} ({cat['percent']:.1f}%)")
    lines.append("")
    if result["priority_fixes"]:
        lines.append("Priority fixes (heaviest gap first):")
        for i, fix in enumerate(result["priority_fixes"], 1):
            lines.append(f"  {i}. [{fix['status']}] {fix['title']} (-{fix['points_lost']:.1f} pts)")
            lines.append(f"     {fix['recommendation']}")
    else:
        lines.append("No gaps found. Keep drills and code words rotating.")
    return "\n".join(lines) + "\n"


def render_csv(result: dict) -> str:
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["id", "category", "title", "status", "weight", "earned", "points_lost", "recommendation"])
    for f in result["findings"]:
        writer.writerow([f["id"], f["category"], f["title"], f["status"],
                         f["weight"], f["earned"], f["points_lost"], f["recommendation"]])
    return buf.getvalue()


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Audit declared controls for AI voice-clone fraud readiness.")
    parser.add_argument("input", help="Path to controls JSON file")
    parser.add_argument("--format", choices=["text", "json", "csv"], default="text")
    parser.add_argument("--fail-below", type=float, default=None,
                        help="Exit 1 if the score is below this threshold (CI gate)")
    args = parser.parse_args(argv)

    try:
        with open(args.input, encoding="utf-8") as fh:
            data = json.load(fh)
        result = audit(data)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    if args.format == "json":
        print(json.dumps(result, indent=2))
    elif args.format == "csv":
        print(render_csv(result), end="")
    else:
        print(render_text(result), end="")

    if args.fail_below is not None and result["score"] < args.fail_below:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

<p align="center">
  <img src="assets/banner.svg" alt="AI Voice Clone Fraud Defense Readiness Checker banner" width="1280">
</p>

<h1 align="center">AI Voice Clone Fraud Defense Readiness Checker</h1>

A dependency-free Python CLI that audits a declared set of organisational controls (JSON) for readiness against AI voice-cloning and deepfake-audio fraud, where a cloned executive, colleague, or family voice urgently asks for a payment, a credential reset, or sensitive data. It scores twelve weighted controls across verification, payment controls, awareness, detection, and response, then produces a ranked fix list in text, JSON, or CSV with a CI gate (`--fail-below`). It reads only a local JSON file, has no network code, and never records or analyses real voices; it is a defensive readiness auditor and classroom lab tool, not a deepfake detector.

## Why this matters

Voice cloning needs only a few seconds of public audio, and a familiar voice on a call used to be strong proof of identity. That assumption is now unsafe. The controls that actually stop these scams are procedural: call back on a known number, confirm out of band, use a code word, require dual payment approval, and give staff a no-blame escalation path when an "executive" demands speed and secrecy.

## Quick start

```bash
python3 ai_voice_clone_fraud_defense_readiness_checker.py examples/sample-exposed.json
python3 ai_voice_clone_fraud_defense_readiness_checker.py examples/sample-hardened.json --format json
python3 ai_voice_clone_fraud_defense_readiness_checker.py examples/sample-critical.json --format csv
# CI gate: fail if readiness is below 65
python3 ai_voice_clone_fraud_defense_readiness_checker.py my-controls.json --fail-below 65
```

No dependencies. Python 3.9+.

## Input format

```json
{
  "organization": "Example Org",
  "controls": {
    "callback_verification": true,
    "code_word_protocol": "partial",
    "dual_approval_payments": false
  }
}
```

Each control is `true` (in place), `"partial"` (half credit), or `false` / absent (missing). Unknown control names are rejected so typos cannot silently inflate a score.

## Controls audited (weights sum to 100)

| Category | Controls |
|---|---|
| Verification | Callback verification (14), out-of-band confirmation (12), code word protocol (10) |
| Payment controls | Dual approval (14), new-payee hold period (10), executive-request escalation (8) |
| Awareness | Staff voice-clone training (8), simulated deepfake drills (6) |
| Detection | Caller-ID spoofing controls (6), voice-biometric reliance review (4) |
| Response | Voice-fraud incident playbook (5), bank fraud escalation path (3) |

Grades: 85+ Ready, 65+ Mostly ready, 40+ Exposed, below 40 Critical.

## Samples

`examples/` contains synthetic hardened, exposed, and critical inputs with their expected text, JSON, and CSV outputs.

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## Classroom use

See `docs/lab-guide.md` for a 45-minute lab: score a fictional company, role-play the verification call (no real voice cloning), and rewrite the payment procedure.

## Author

Sajid Hussain Raza, University Cyber Security Lecturer, AI Security Engineer and AI Red Teamer, Director and Co-founder of Cyber Legends, Lahore. More at https://cyberlegends.org

## Licence

MIT. See `LICENSE`.

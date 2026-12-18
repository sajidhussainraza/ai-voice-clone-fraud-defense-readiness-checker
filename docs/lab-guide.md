# Lab Guide: AI Voice Clone Fraud Defense Readiness (45 minutes)

Audience: cybersecurity / AI security students. No real voice cloning is used or needed; the scenario is described, not performed.

## Learning outcomes

- Explain why a familiar voice is no longer proof of identity.
- Identify the procedural controls that stop voice-clone payment fraud.
- Score an organisation's readiness and prioritise fixes by risk weight.

## Steps

1. **Scenario (5 min).** A finance officer receives a call that sounds exactly like the CEO, asking for an urgent, confidential payment to a new supplier. Discuss: what would you do, and what would your current workplace procedure make easy or hard?
2. **Score the exposed sample (10 min).**
   `python3 ai_voice_clone_fraud_defense_readiness_checker.py examples/sample-exposed.json`
   Note the score, the category breakdown, and the top three priority fixes.
3. **Compare (10 min).** Run the hardened and critical samples. Which single control moves the score most, and why is callback verification weighted so heavily?
4. **Fix the fictional company (15 min).** Edit a copy of `sample-exposed.json`: you may flip only three controls to `true`. Choose the three that raise the score most, re-run, and justify your picks to the class. Then discuss which fix is cheapest to implement in a real small business.
5. **Write the procedure (5 min).** Draft a five-line payment-verification procedure a real finance team could pin above a desk, including a code word rule and a no-blame escalation line.

## Discussion questions

- Why is voice biometrics alone a weak control against cloning?
- How should families adapt the code word idea for emergency calls?
- What should happen in the first hour after a suspected voice-fraud payment?

## Safety note

This lab is defensive. Do not clone or imitate any real person's voice, and do not test these techniques on people without explicit written consent and institutional approval.

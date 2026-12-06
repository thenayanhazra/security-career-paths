# Interviews and portfolios

*Last reviewed: December 2026*

Most candidates who reach an interview already have similar CVs. What separates the people who get offers is **clear evidence of practical work**—a small, legible portfolio you can explain deeply in an interview. This guide focuses on what makes a portfolio stand out across every path family. For interview stages, a two-week prep plan, 40 model answers and common points of failure, see [Interview preparation](interview-preparation.md).

## What makes a strong portfolio

Hiring managers rarely spend more than five minutes looking at a candidate's GitHub or blog before an interview. Two or three complete, well-explained projects beat ten half-finished tutorials.

| Weak portfolio item | Strong portfolio item |
|---|---|
| A screenshot of completing a guided room | A short write-up explaining the vulnerability or alert, how you investigated it, and how you would detect or fix it |
| A fork of someone else's script with no notes | A small tool you wrote yourself, with a clear README, sample input/output, and known limitations |
| "Built a home lab" with no details | An architecture diagram, what telemetry you collected, one attack you simulated, and the detection rule or control change that followed |
| A generic policy copied from a template | A policy or risk assessment tailored to a realistic company, explicitly stating trade-offs and what you chose not to require |

Every project README should answer four questions in its first screen:

1. **What problem or risk it addresses** (one or two plain sentences)
2. **Architecture or methodology** (a short diagram, data flow or threat model)
3. **How you tested and verified it** (reproducible commands, sample output, attack simulation or review criteria)
4. **Known limitations and what you would improve next** (honest trade-offs signal senior judgement)

## Concrete portfolio ideas by family

| Family | High-signal portfolio projects |
|---|---|
| **Defend** | Home lab architecture + 5 tested Sigma/KQL detections mapped to MITRE ATT&CK with false-positive notes; an incident investigation write-up from public telemetry (`botsv3`, pcap or Velociraptor); a risk-based CVE prioritisation workbook using KEV/EPSS |
| **Attack and assess** | Clean, anonymised penetration-test report sample against a local vulnerable app (`OWASP Juice Shop`, `crAPI`); a responsible disclosure or reproduced-CVE root-cause analysis; a small fuzzing harness with crash triage notes |
| **Build** | A reusable Terraform landing zone with least-privilege IAM, logging and policy-as-code checks; a threat model + fixed pull request for an open-source app; a local Keycloak OIDC/PKCE lab; an emulated `OWASP IoTGoat` firmware analysis report |
| **Govern** | A realistic DPIA for an AI-assisted customer workflow; an ISO 27001 / NIST CSF 2.0 control-evidence matrix for a fictional SaaS startup; a role-specific finance payment-fraud tabletop kit with behaviour metrics |
| **AI security** | An automated `promptfoo` or `Inspect` regression evaluation suite measuring attack success rate and false refusals on a sample agent; a threat model and least-privilege redesign for an MCP tool server |
| **Leadership** | A one-page board briefing on a hypothetical major incident; a 90-day risk-and-resource roadmap for an inherited four-person security team |

## Sample interview questions by family

Rather than reciting definitions, expect open-ended scenarios where interviewers test how you scope a problem, weigh trade-offs and close with a mitigation or decision. Jump straight to the full question bank with structured model answers and common failure points in [Interview preparation](interview-preparation.md#typical-interview-questions-and-strong-answers):

- **[Universal fundamentals & live scripting](interview-preparation.md#universal-fundamentals):** HTTPS/TLS end to end, AuthN/AuthZ/audit, applied crypto & Argon2id, CVSS vs risk, 5 GB auth-log scripting, and TLS certificate errors.
- **[Defend](interview-preparation.md#defend):** encoded PowerShell triage, phishing header/BEC analysis, Linux host triage, 95% false-positive alert tuning, Friday CVSS 9.8 triage, lateral-movement containment, CTI confidence briefing, and multi-cloud telemetry architecture.
- **[Attack and assess](interview-preparation.md#attack-and-assess):** 5-day web/API pentest scoping, Active Directory/Kerberoasting, root-cause elimination (IDOR/SSRF/SQLi), and C parser fuzzing & triage.
- **[Build](interview-preparation.md#build):** HTTP/WAF log triage, webhook SSRF threat modelling, cloud IAM evaluation & leaked keys, deployment-speed pushback, OAuth/OIDC/PKCE & NHIs, OT safety constraints, IoT secure boot, scaling AppSec across 500 engineers, and zero-trust/secrets migration.
- **[Govern](interview-preparation.md#govern):** verifying quarterly access reviews, vendor risk decisions before launch, LLM privacy/DPIA review, redesigning human-risk programmes, and shadow AI governance (EU AI Act / ISO 42001).
- **[AI security](interview-preparation.md#ai-security):** indirect prompt injection on a refund agent, automated AI red-team evaluation harnesses, and enterprise MCP server supply-chain governance.
- **[Leadership & behavioural](interview-preparation.md#leadership):** first 90-day plan, three-minute board incident brief, executive ransomware tabletops, owning security mistakes, and resolving engineering disagreements.

## Handling take-home exercises and live scenarios

- **Clarify scope and rules early:** confirm assumptions, allowed tools (including AI policy) and target audience before starting.
- **Think out loud and never bluff:** state hypotheses, what evidence confirms or falsifies them, and say *"I don't know, here is how I would verify"* rather than guessing.
- **Close with the fix or decision:** stopping at the bug or alert leaves half the job undone—always finish with containment, detection, root-cause remediation or business risk framing.

For full stage-by-stage tactics and the 17 most common rejection traps, see [Points of failure](interview-preparation.md#points-of-failure-why-strong-candidates-get-rejected) and [Handling take-home exercises, live labs and closing questions](interview-preparation.md#handling-take-home-exercises-live-labs-and-closing-questions).

## Questions worth asking the interviewer

Treat interviews as two-way due diligence. Ask about normal vs bad weeks, how security-vs-engineering disagreements are resolved, the split between reactive tickets and proactive engineering, and what success looks like at six months. See [High-signal questions and team red flags](interview-preparation.md#high-signal-questions-to-ask-your-interviewers) and [After the interview: debriefing and evaluating an offer](interview-preparation.md#after-the-interview-debriefing-and-evaluating-an-offer).

---

[← Overview](../README.md) · [All paths](../README.md#the-paths)

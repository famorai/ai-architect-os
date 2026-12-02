# Operating Model and Continuous Improvement

## Daily routine (60–90 minutes)
1. Review open missions, incidents, model/provider health and failed evaluations.
2. Select one bounded engineering or learning mission.
3. Research primary sources and update technical notes with access dates.
4. Implement in a branch; run tests and evaluation.
5. Request independent code/security/architecture review as appropriate.
6. Record decision, evidence, lessons and next action.

## Weekly routine
- Run the full regression/evaluation suite.
- Review free-tier model availability, limits, terms and latency.
- Compare at least one alternative model on the same benchmark.
- Review memory quality: stale, duplicate, conflicting and low-confidence entries.
- Review dependency vulnerabilities and update policy.
- Publish one portfolio artifact: case study, ADR, diagram, demo or benchmark report.

## Monthly routine
- Reassess architecture against NFRs and observed telemetry.
- Review cost, latency, availability and provider concentration risk.
- Run threat-model refresh and incident tabletop.
- Retire unused agents/skills and consolidate duplicated instructions.
- Update roadmap based on evidence, not novelty.

## Safe self-improvement loop
Observe → propose → create experiment → evaluate against frozen baseline → independent review → human approval → merge → monitor → rollback if regression.
The system may propose edits to skills/prompts in a branch, but cannot directly alter policy, permissions, secrets or production configuration.

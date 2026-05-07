## Summary

<!-- 1-3 bullets on what this changes and why. Don't paraphrase the diff. -->

## ADR

<!-- Link to the ADR if this PR adds a new dependency, agent, shared event,
     model-routing change, or memory-architecture change. Otherwise: "N/A". -->

## Test plan

- [ ] Unit tests added / updated
- [ ] Integration tests added / updated (if behavior crosses package boundaries)
- [ ] Eval cassettes re-recorded if prompts changed
- [ ] Manual smoke against `make dev` locally

## Observability

<!-- Spans added? Log fields changed? New SLO impact? -->

## Rollback

<!-- One sentence on how to revert if this breaks production. -->

## OWASP checklist (only if touching `services/api/`)

- [ ] Auth required on new endpoints
- [ ] Input size limits set
- [ ] Rate-limited
- [ ] Errors do not leak internals
- [ ] CORS allowlist updated if needed

## Prompt diff (only if touching `prompts/` or agent system prompts)

<!-- Paste the rendered before/after for a representative input. -->
